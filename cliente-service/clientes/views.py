import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cliente
from .publisher import publicar_cliente_creado
from .serializers import ClienteSerializer

logger = logging.getLogger(__name__)


class ClienteCreateView(APIView):
    """
    GET  /clientes/      — Lista todos los clientes
    POST /clientes/      — Crea un cliente y publica evento en RabbitMQ
    """

    def get(self, request):
        clientes = Cliente.objects.all()
        serializer = ClienteSerializer(clientes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ClienteSerializer(data=request.data)

        if not serializer.is_valid():
            logger.warning(
                f'[cliente-service] Datos inválidos: {serializer.errors}'
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        cliente: Cliente = serializer.save()
        logger.info(
            f'[cliente-service] Cliente creado: '
            f'id={cliente.id}, nombre={cliente.nombre}, email={cliente.email}'
        )

        # Payload del evento
        cliente_data = {
            'id': str(cliente.id),
            'nombre': cliente.nombre,
            'email': cliente.email,
            'fecha_registro': cliente.fecha_registro.isoformat(),
        }

        # Publicar evento de forma asíncrona (best-effort)
        publicado = publicar_cliente_creado(cliente_data)
        if not publicado:
            logger.warning(
                f'[cliente-service] El evento cliente_creado NO pudo publicarse '
                f'para cliente_id={cliente.id}. El cliente fue guardado en BD.'
            )

        return Response(
            {**serializer.data, 'evento_publicado': publicado},
            status=status.HTTP_201_CREATED,
        )
