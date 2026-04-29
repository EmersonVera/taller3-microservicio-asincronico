from django.contrib import admin

from .models import EmailAuditoria


@admin.register(EmailAuditoria)
class EmailAuditoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente_id', 'email', 'fecha_envio', 'estado')
    list_filter = ('estado',)
    search_fields = ('cliente_id', 'email')
    readonly_fields = ('id', 'fecha_envio')
