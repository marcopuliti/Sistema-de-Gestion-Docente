from django.contrib import admin
from .models import Departamento, Area, Asignatura, Docente, Cargo


@admin.register(Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'departamento')
    list_filter = ('departamento',)
    search_fields = ('nombre',)


@admin.register(Asignatura)
class AsignaturaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'area')
    list_filter = ('area__departamento',)
    search_fields = ('nombre', 'codigo')


class CargoInline(admin.TabularInline):
    model = Cargo
    extra = 1
    fields = ('tipo', 'dedicacion', 'caracter', 'departamento', 'area', 'estado', 'fecha_inicio')


@admin.register(Docente)
class DocenteAdmin(admin.ModelAdmin):
    list_display = ('apellido', 'nombre', 'dni', 'legajo', 'email')
    search_fields = ('apellido', 'nombre', 'dni', 'legajo')
    inlines = [CargoInline]


@admin.register(Cargo)
class CargoAdmin(admin.ModelAdmin):
    list_display = ('docente', 'tipo', 'dedicacion', 'caracter', 'departamento', 'area', 'estado')
    list_filter = ('tipo', 'dedicacion', 'caracter', 'estado', 'departamento')
    search_fields = ('docente__apellido', 'docente__nombre', 'docente__dni')
    filter_horizontal = ('asignaturas',)
