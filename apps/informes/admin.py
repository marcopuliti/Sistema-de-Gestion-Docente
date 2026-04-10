from django.contrib import admin
from .models import InformeActividades


@admin.register(InformeActividades)
class InformeActividadesAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'anio', 'periodo', 'estado', 'fecha_presentacion')
    list_filter = ('estado', 'anio', 'periodo')
    search_fields = ('cargo__docente__apellido',)
