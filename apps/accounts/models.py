from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    es_admin_secretaria = models.BooleanField(
        default=False,
        verbose_name='Es Admin/Secretaría',
        help_text='Puede gestionar y aprobar documentos de todos los docentes.'
    )

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f"{self.get_full_name() or self.username}"

    @property
    def tiene_perfil_docente(self):
        return hasattr(self, 'docente')
