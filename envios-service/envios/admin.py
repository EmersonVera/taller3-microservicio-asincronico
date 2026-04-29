from django.contrib import admin

from .models import Envio


@admin.register(Envio)
class EnvioAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente_id', 'estado', 'fecha_creacion')
    list_filter = ('estado',)
    search_fields = ('cliente_id',)
    readonly_fields = ('id', 'fecha_creacion')
