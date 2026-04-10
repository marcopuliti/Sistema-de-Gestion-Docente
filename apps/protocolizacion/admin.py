from django.contrib import admin
from .models import Protocolizacion, MiembroEquipo


class MiembroEquipoInline(admin.TabularInline):
    model = MiembroEquipo
    extra = 0
    fields = ('orden', 'docente_nombre', 'funcion', 'cargo', 'dedicacion')


@admin.register(Protocolizacion)
class ProtocolizacionAdmin(admin.ModelAdmin):
    list_display = ('asignatura', 'cargo', 'anio', 'get_periodo_display', 'estado', 'fecha_presentacion')
    list_filter = ('estado', 'anio', 'periodo')
    search_fields = ('asignatura__nombre', 'cargo__docente__apellido', 'carrera')
    inlines = [MiembroEquipoInline]
    readonly_fields = ('creado_en', 'actualizado_en', 'fecha_presentacion')
