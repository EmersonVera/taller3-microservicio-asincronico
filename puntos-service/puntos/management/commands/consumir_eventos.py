"""
Management command: consumir_eventos
Servicio: puntos-service

Escucha el exchange 'cliente_events' (fanout) a través de la cola
'puntos_queue' y, ante cada evento 'cliente_creado', registra
un nuevo cliente con puntos = 0 en la base de datos propia.
"""
import json
import logging
import os
import time

import pika
from django.core.management.base import BaseCommand

logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.environ.get('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.environ.get('RABBITMQ_USER', 'guest')
RABBITMQ_PASS = os.environ.get('RABBITMQ_PASS', 'guest')

EXCHANGE_NAME = 'cliente_events'
QUEUE_NAME = 'puntos_queue'


class Command(BaseCommand):
    help = 'Consume eventos cliente_creado y crea registros de puntos iniciales'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('[puntos-service] Iniciando consumidor RabbitMQ...')
        )

        while True:
            try:
                self._conectar_y_consumir()
            except KeyboardInterrupt:
                self.stdout.write(
                    self.style.WARNING('[puntos-service] Consumidor detenido manualmente.')
                )
                break
            except Exception as exc:
                logger.error(f'[puntos-service] Conexion perdida: {exc}')
                self.stdout.write(
                    self.style.ERROR(
                        f'[puntos-service] Error de conexion: {exc}. '
                        'Reconectando en 5 segundos...'
                    )
                )
                time.sleep(5)

    # ─────────────────────────────────────────────────────────────────────────
    def _conectar_y_consumir(self):
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials,
            heartbeat=600,
            blocked_connection_timeout=300,
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        # Declarar exchange (idempotente)
        channel.exchange_declare(
            exchange=EXCHANGE_NAME,
            exchange_type='fanout',
            durable=True,
        )

        # Declarar cola y hacer binding al exchange
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME)

        # Un mensaje a la vez para no sobrecargar el servicio
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(
            queue=QUEUE_NAME,
            on_message_callback=self._procesar_mensaje,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'[puntos-service] Esperando mensajes en cola "{QUEUE_NAME}"...'
            )
        )
        channel.start_consuming()

    # ─────────────────────────────────────────────────────────────────────────
    def _procesar_mensaje(self, ch, method, properties, body):
        try:
            data = json.loads(body)
            cliente_id = data['id']

            self.stdout.write(
                f'[puntos-service] Evento recibido — cliente_id={cliente_id}'
            )
            logger.info(f'[puntos-service] Procesando evento: {data}')

            from puntos.models import Puntos

            puntos_obj, created = Puntos.objects.get_or_create(
                cliente_id=cliente_id,
                defaults={'puntos': 0},
            )

            if created:
                logger.info(
                    f'[puntos-service] Registro creado: '
                    f'id={puntos_obj.id}, cliente_id={cliente_id}, puntos=0'
                )
                self.stdout.write(
                    self.style.SUCCESS(
                        f'[puntos-service] Puntos inicializados '
                        f'para cliente_id={cliente_id} (puntos=0)'
                    )
                )
            else:
                logger.warning(
                    f'[puntos-service] El cliente_id={cliente_id} ya tenia puntos registrados.'
                )

            ch.basic_ack(delivery_tag=method.delivery_tag)

        except Exception as exc:
            logger.error(f'[puntos-service] Error procesando mensaje: {exc}')
            self.stdout.write(self.style.ERROR(f'[puntos-service] Error: {exc}'))
            # requeue=False para evitar bucle infinito con mensajes malformados
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
