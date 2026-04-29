from django.db import models


class Puntos(models.Model):
    # cliente_id es un string porque viene del evento (UUID o int como string)
    cliente_id = models.CharField(max_length=50, unique=True)
    puntos = models.IntegerField(default=0)

    class Meta:
        db_table = 'puntos'
        verbose_name = 'Puntos'
        verbose_name_plural = 'Puntos'

    def __str__(self):
        return f'Cliente {self.cliente_id}: {self.puntos} puntos'
