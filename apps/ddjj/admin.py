from django.contrib import admin
from .models import DDJJCargosHorarios, OtroCargo


class OtroCargoInline(admin.TabularInline):
    model = OtroCargo
    extra = 0
    fields = ('tipo', 'orden', 'funcion', 'horas_semanales', 'en_licencia')
    readonly_fields = ('tipo', 'orden')


@admin.register(DDJJCargosHorarios)
class DDJJCargosHorariosAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'anio', 'get_periodo_display', 'estado', 'fecha_presentacion')
    list_filter = ('estado', 'anio', 'periodo')
    search_fields = ('cargo__docente__apellido', 'cargo__docente__cuil')
    inlines = [OtroCargoInline]
    readonly_fields = ('creado_en', 'actualizado_en', 'fecha_presentacion')
