from django.db import models


class Cliente(models.Model):
    nombre = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'clientes'
        ordering = ['-fecha_registro']

    def __str__(self):
        return f'{self.nombre} <{self.email}>'
