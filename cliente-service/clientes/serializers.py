from rest_framework import serializers

from .models import Cliente


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'nombre', 'email', 'fecha_registro']
        read_only_fields = ['id', 'fecha_registro']

    def validate_email(self, value):
        return value.lower().strip()
