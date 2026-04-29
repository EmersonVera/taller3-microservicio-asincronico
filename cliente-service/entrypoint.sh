#!/bin/bash
set -e

echo "======================================"
echo " [cliente-service] Iniciando setup..."
echo "======================================"

echo ">>> Esperando a PostgreSQL en $DB_HOST:$DB_PORT..."
until python -c "
import psycopg2, os, sys
try:
    conn = psycopg2.connect(
        host=os.environ['DB_HOST'],
        port=os.environ.get('DB_PORT', '5432'),
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD'],
        dbname=os.environ['DB_NAME']
    )
    conn.close()
    sys.exit(0)
except Exception as e:
    print(f'  PostgreSQL no disponible: {e}')
    sys.exit(1)
"; do
  echo "  Reintentando conexion a PostgreSQL..."
  sleep 2
done
echo ">>> PostgreSQL disponible!"

echo ">>> Esperando a RabbitMQ en $RABBITMQ_HOST:$RABBITMQ_PORT..."
until python -c "
import pika, os, sys
try:
    credentials = pika.PlainCredentials(
        os.environ.get('RABBITMQ_USER', 'guest'),
        os.environ.get('RABBITMQ_PASS', 'guest')
    )
    params = pika.ConnectionParameters(
        host=os.environ.get('RABBITMQ_HOST', 'rabbitmq'),
        port=int(os.environ.get('RABBITMQ_PORT', '5672')),
        credentials=credentials
    )
    connection = pika.BlockingConnection(params)
    connection.close()
    sys.exit(0)
except Exception as e:
    print(f'  RabbitMQ no disponible: {e}')
    sys.exit(1)
"; do
  echo "  Reintentando conexion a RabbitMQ..."
  sleep 3
done
echo ">>> RabbitMQ disponible!"

echo ">>> Ejecutando migraciones..."
python manage.py migrate --noinput

echo ">>> Iniciando proceso principal..."
exec "$@"
