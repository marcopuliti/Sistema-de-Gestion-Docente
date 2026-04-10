from django.db import models


class SolicitudInasistencia(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PE', 'Pendiente'
        JUSTIFICADA = 'JU', 'Justificada'
        RECHAZADA = 'RE', 'Rechazada'

    class TipoMotivo(models.TextChoices):
        ENFERMEDAD = 'EN', 'Enfermedad'
        FAMILIAR = 'FA', 'Razones Familiares'
        CAPACITACION = 'CA', 'Capacitación / Congreso'
        TRAMITE = 'TR', 'Trámite Oficial'
        DUELO = 'DU', 'Duelo'
        OTRO = 'OT', 'Otro'

    cargo = models.ForeignKey(
        'docentes.Cargo', on_delete=models.CASCADE,
        related_name='inasistencias', verbose_name='Cargo'
    )
    fecha_desde = models.DateField(verbose_name='Fecha Desde')
    fecha_hasta = models.DateField(verbose_name='Fecha Hasta')
    tipo_motivo = models.CharField(
        max_length=2, choices=TipoMotivo.choices, verbose_name='Tipo de Motivo'
    )
    descripcion_motivo = models.TextField(verbose_name='Descripción del Motivo')
    adjunto = models.FileField(
        upload_to='inasistencias/', null=True, blank=True,
        verbose_name='Certificado / Documentación'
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
        verbose_name = 'Solicitud de Inasistencia'
        verbose_name_plural = 'Solicitudes de Inasistencias'
        ordering = ['-fecha_solicitud']

    def __str__(self):
        return (
            f"Inasistencia — {self.cargo.docente} — "
            f"{self.fecha_desde} al {self.fecha_hasta}"
        )

    @property
    def cantidad_dias(self):
        delta = self.fecha_hasta - self.fecha_desde
        return delta.days + 1
