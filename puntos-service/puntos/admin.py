from django.contrib import admin

from .models import Puntos


@admin.register(Puntos)
class PuntosAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente_id', 'puntos')
    search_fields = ('cliente_id',)
