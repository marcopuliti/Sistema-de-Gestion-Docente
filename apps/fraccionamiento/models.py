from django.db import models
from django.utils import timezone


class SolicitudFraccionamiento(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PE', 'Pendiente'
        APROBADA = 'AP', 'Aprobada'
        RECHAZADA = 'RE', 'Rechazada'

    cargo = models.ForeignKey(
        'docentes.Cargo', on_delete=models.CASCADE,
        related_name='fraccionamientos', verbose_name='Cargo'
    )
    fecha_desde = models.DateField(verbose_name='Fecha Desde')
    fecha_hasta = models.DateField(verbose_name='Fecha Hasta')
    horario_original = models.TextField(
        verbose_name='Descripción del Horario Original',
        help_text='Detalle el horario que será modificado.'
    )
    horario_propuesto = models.TextField(
        verbose_name='Horario Propuesto',
        help_text='Detalle cómo se fraccionará el horario.'
    )
    justificacion = models.TextField(verbose_name='Justificación')
    adjunto = models.FileField(
        upload_to='fraccionamiento/', null=True, blank=True,
        verbose_name='Documentación Adjunta'
    )
    observaciones_admin = models.TextField(
        blank=True, verbose_name='Observaciones de Secretaría'
    )
    estado = models.CharField(
        max_length=2, choices=Estado.choices,
        default=Estado.PENDIENTE, verbose_name='Estado'
    )
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Solicitud de Fraccionamiento'
        verbose_name_plural = 'Solicitudes de Fraccionamiento'
        ordering = ['-fecha_solicitud']

    def __str__(self):
        return (
            f"Fraccionamiento — {self.cargo.docente} — "
            f"{self.fecha_desde} al {self.fecha_hasta}"
        )
