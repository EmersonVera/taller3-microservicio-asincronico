from django.db import models


class Envio(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_camino', 'En camino'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    cliente_id = models.CharField(max_length=50)
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'envios'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f'Envio #{self.id} — Cliente {self.cliente_id}: {self.estado}'
