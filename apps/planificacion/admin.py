from django.contrib import admin
from .models import PlanificacionAnual


@admin.register(PlanificacionAnual)
class PlanificacionAnualAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'asignatura', 'anio', 'get_periodo_display', 'estado')
    list_filter = ('estado', 'anio')
    search_fields = ('cargo__docente__apellido', 'asignatura__nombre')
