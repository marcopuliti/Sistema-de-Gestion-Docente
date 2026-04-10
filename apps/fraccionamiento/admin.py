from django.contrib import admin
from .models import SolicitudFraccionamiento


@admin.register(SolicitudFraccionamiento)
class SolicitudFraccionamientoAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'fecha_desde', 'fecha_hasta', 'estado', 'fecha_solicitud')
    list_filter = ('estado',)
    search_fields = ('cargo__docente__apellido',)
