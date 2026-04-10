from django.db import models
from django.utils import timezone


class InformeActividades(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = 'BO', 'Borrador'
        PRESENTADO = 'PR', 'Presentado'
        APROBADO = 'AP', 'Aprobado'
        RECHAZADO = 'RE', 'Rechazado'

    class Periodo(models.TextChoices):
        PRIMER_CUATRIMESTRE = '1C', '1º Cuatrimestre'
        SEGUNDO_CUATRIMESTRE = '2C', '2º Cuatrimestre'
        ANUAL = 'AN', 'Anual'

    cargo = models.ForeignKey(
        'docentes.Cargo', on_delete=models.CASCADE,
        related_name='informes', verbose_name='Cargo'
    )
    anio = models.IntegerField(verbose_name='Año')
    periodo = models.CharField(
        max_length=2, choices=Periodo.choices,
        default=Periodo.ANUAL, verbose_name='Período'
    )
    # Actividades de Docencia
    actividades_docencia = models.TextField(
        verbose_name='Actividades de Docencia',
        help_text='Descripción de clases dictadas, evaluaciones tomadas, etc.'
    )
    # Actividades de Investigación
    actividades_investigacion = models.TextField(
        blank=True, verbose_name='Actividades de Investigación'
    )
    # Actividades de Extensión
    actividades_extension = models.TextField(
        blank=True, verbose_name='Actividades de Extensión'
    )
    # Actividades Institucionales
    actividades_institucionales = models.TextField(
        blank=True, verbose_name='Actividades Institucionales / Gestión'
    )
    # Otras actividades
    otras_actividades = models.TextField(
        blank=True, verbose_name='Otras Actividades'
    )
    observaciones_docente = models.TextField(
        blank=True, verbose_name='Observaciones del Docente'
    )
    observaciones_admin = models.TextField(
        blank=True, verbose_name='Observaciones de Secretaría'
    )
    estado = models.CharField(
        max_length=2, choices=Estado.choices,
        default=Estado.BORRADOR, verbose_name='Estado'
    )
    fecha_presentacion = models.DateTimeField(
        null=True, blank=True, verbose_name='Fecha de Presentación'
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Informe de Actividades'
        verbose_name_plural = 'Informes de Actividades'
        ordering = ['-anio', '-periodo']
        unique_together = ['cargo', 'anio', 'periodo']

    def __str__(self):
        return f"Informe — {self.cargo.docente} — {self.anio} {self.get_periodo_display()}"

    @property
    def puede_editar(self):
        return self.estado in [self.Estado.BORRADOR, self.Estado.RECHAZADO]

    def presentar(self):
        self.estado = self.Estado.PRESENTADO
        self.fecha_presentacion = timezone.now()
        self.save()
