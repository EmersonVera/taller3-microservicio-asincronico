from django.db import models


class EmailAuditoria(models.Model):
    ESTADO_CHOICES = [
        ('enviado', 'Enviado'),
        ('error', 'Error'),
    ]

    cliente_id = models.CharField(max_length=50)
    email = models.EmailField()
    fecha_envio = models.DateTimeField()
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES)

    class Meta:
        db_table = 'emails_auditoria'
        ordering = ['-fecha_envio']
        verbose_name = 'Auditoría de Email'
        verbose_name_plural = 'Auditorías de Email'

    def __str__(self):
        return f'Email a {self.email} [{self.estado}] — {self.fecha_envio:%Y-%m-%d %H:%M}'
