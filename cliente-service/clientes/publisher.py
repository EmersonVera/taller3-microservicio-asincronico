"""
Publisher RabbitMQ para cliente-service.

Publica eventos en el exchange 'cliente_events' (fanout).
Las colas suscriptoras (puntos_queue, envios_queue, email_queue)
recibirán todos los mensajes automáticamente por el binding.
"""
import json
import logging
import os
import time

import pika

logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.environ.get('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.environ.get('RABBITMQ_USER', 'guest')
RABBITMQ_PASS = os.environ.get('RABBITMQ_PASS', 'guest')

EXCHANGE_NAME = 'cliente_events'


def _get_connection() -> pika.BlockingConnection:
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300,
    )
    return pika.BlockingConnection(parameters)


def publicar_cliente_creado(cliente_data: dict, max_retries: int = 5) -> bool:
    """
    Publica el evento 'cliente_creado' en el exchange fanout.

    Args:
        cliente_data: Diccionario con los datos del cliente
                      {'id', 'nombre', 'email', 'fecha_registro'}
        max_retries:  Número máximo de reintentos ante fallos

    Returns:
        True si el evento fue publicado correctamente, False en caso contrario.
    """
    for attempt in range(1, max_retries + 1):
        try:
            connection = _get_connection()
            channel = connection.channel()

            # Declarar el exchange (idempotente)
            channel.exchange_declare(
                exchange=EXCHANGE_NAME,
                exchange_type='fanout',
                durable=True,
            )

            message = json.dumps(cliente_data, default=str)

            channel.basic_publish(
                exchange=EXCHANGE_NAME,
                routing_key='',          # fanout ignora el routing_key
                body=message,
                properties=pika.BasicProperties(
                    delivery_mode=2,     # Mensaje persistente
                    content_type='application/json',
                ),
            )

            connection.close()
            logger.info(
                f'[cliente-service] Evento cliente_creado publicado '
                f'(cliente_id={cliente_data.get("id")})'
            )
            return True

        except Exception as exc:
            logger.error(
                f'[cliente-service] Error publicando evento '
                f'(intento {attempt}/{max_retries}): {exc}'
            )
            if attempt < max_retries:
                wait = 2 ** (attempt - 1)   # Backoff exponencial: 1s, 2s, 4s...
                logger.info(f'[cliente-service] Reintentando en {wait}s...')
                time.sleep(wait)

    logger.error(
        '[cliente-service] No se pudo publicar el evento después de '
        f'{max_retries} intentos.'
    )
    return False
