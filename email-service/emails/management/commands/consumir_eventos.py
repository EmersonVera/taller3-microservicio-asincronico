"""
Management command: consumir_eventos
Servicio: email-service

Escucha el exchange 'cliente_events' (fanout) a través de la cola
'email_queue' y, ante cada evento 'cliente_creado':
  1. Simula el envío de un email (imprime en consola).
  2. Guarda un registro de auditoría en la tabla 'emails_auditoria'.
"""
import json
import logging
import os
import time

import pika
from django.core.management.base import BaseCommand
from django.utils import timezone

logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.environ.get('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.environ.get('RABBITMQ_USER', 'guest')
RABBITMQ_PASS = os.environ.get('RABBITMQ_PASS', 'guest')

EXCHANGE_NAME = 'cliente_events'
QUEUE_NAME = 'email_queue'


class Command(BaseCommand):
    help = 'Consume eventos cliente_creado, simula envío de email y guarda auditoría'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('[email-service] Iniciando consumidor RabbitMQ...')
        )

        while True:
            try:
                self._conectar_y_consumir()
            except KeyboardInterrupt:
                self.stdout.write(
                    self.style.WARNING('[email-service] Consumidor detenido manualmente.')
                )
                break
            except Exception as exc:
                logger.error(f'[email-service] Conexion perdida: {exc}')
                self.stdout.write(
                    self.style.ERROR(
                        f'[email-service] Error de conexion: {exc}. '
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

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(
            queue=QUEUE_NAME,
            on_message_callback=self._procesar_mensaje,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'[email-service] Esperando mensajes en cola "{QUEUE_NAME}"...'
            )
        )
        channel.start_consuming()

    # ─────────────────────────────────────────────────────────────────────────
    def _procesar_mensaje(self, ch, method, properties, body):
        data = {}
        estado_auditoria = 'error'
        fecha_envio = timezone.now()

        try:
            data = json.loads(body)
            cliente_id = data['id']
            email = data.get('email', '')
            nombre = data.get('nombre', 'Cliente')

            self.stdout.write(
                f'[email-service] Evento recibido — cliente_id={cliente_id}'
            )
            logger.info(f'[email-service] Procesando evento: {data}')

            # ── Simulación de envío de email ──────────────────────────────
            self.stdout.write('')
            self.stdout.write('=' * 55)
            self.stdout.write(self.style.SUCCESS('  [EMAIL SIMULADO]'))
            self.stdout.write(f'  Para:    {email}')
            self.stdout.write(f'  Asunto:  Bienvenido/a a nuestro servicio')
            self.stdout.write(f'  Cuerpo:')
            self.stdout.write(f'    Hola {nombre},')
            self.stdout.write(f'    Tu cuenta ha sido creada exitosamente.')
            self.stdout.write(f'    Cliente ID: {cliente_id}')
            self.stdout.write(f'    Fecha: {fecha_envio.strftime("%Y-%m-%d %H:%M:%S")}')
            self.stdout.write('=' * 55)
            self.stdout.write('')

            estado_auditoria = 'enviado'

        except Exception as exc:
            logger.error(f'[email-service] Error al procesar/enviar email: {exc}')
            self.stdout.write(self.style.ERROR(f'[email-service] Error: {exc}'))
            estado_auditoria = 'error'

        finally:
            # ── Guardar auditoría siempre (éxito o error) ─────────────────
            try:
                from emails.models import EmailAuditoria

                auditoria = EmailAuditoria.objects.create(
                    cliente_id=data.get('id', 'desconocido'),
                    email=data.get('email', ''),
                    fecha_envio=fecha_envio,
                    estado=estado_auditoria,
                )
                logger.info(
                    f'[email-service] Auditoria guardada: '
                    f'id={auditoria.id}, email={auditoria.email}, '
                    f'estado={auditoria.estado}'
                )
                self.stdout.write(
                    self.style.SUCCESS(
                        f'[email-service] Auditoria #{auditoria.id} guardada '
                        f'(estado={estado_auditoria})'
                    )
                )
            except Exception as db_exc:
                logger.error(f'[email-service] Error guardando auditoria: {db_exc}')

            if estado_auditoria == 'enviado':
                ch.basic_ack(delivery_tag=method.delivery_tag)
            else:
                # No reencolar mensajes malformados
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
