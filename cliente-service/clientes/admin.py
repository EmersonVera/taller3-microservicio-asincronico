from django.contrib import admin

from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'email', 'fecha_registro')
    search_fields = ('nombre', 'email')
    readonly_fields = ('id', 'fecha_registro')
