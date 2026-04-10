from django.contrib import admin
from .models import SolicitudInasistencia


@admin.register(SolicitudInasistencia)
class SolicitudInasistenciaAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'fecha_desde', 'fecha_hasta', 'tipo_motivo', 'estado')
    list_filter = ('estado', 'tipo_motivo')
    search_fields = ('cargo__docente__apellido',)
