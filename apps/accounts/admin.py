from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'get_full_name', 'email', 'es_admin_secretaria', 'is_active')
    list_filter = ('es_admin_secretaria', 'is_active', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Rol en el Sistema', {'fields': ('es_admin_secretaria',)}),
    )
