from django.db import models
from django.utils import timezone


class PlanificacionAnual(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = 'BO', 'Borrador'
        PRESENTADA = 'PR', 'Presentada'
        APROBADA = 'AP', 'Aprobada'
        RECHAZADA = 'RE', 'Rechazada'

    class Periodo(models.IntegerChoices):
        ANUAL = 0, 'Anual'
        PRIMER_CUATRIMESTRE = 1, '1º Cuatrimestre'
        SEGUNDO_CUATRIMESTRE = 2, '2º Cuatrimestre'

    cargo = models.ForeignKey(
        'docentes.Cargo', on_delete=models.CASCADE,
        related_name='planificaciones', verbose_name='Cargo'
    )
    asignatura = models.ForeignKey(
        'docentes.Asignatura', on_delete=models.PROTECT,
        verbose_name='Asignatura'
    )
    anio = models.IntegerField(verbose_name='Año')
    periodo = models.IntegerField(
        choices=Periodo.choices, default=Periodo.ANUAL, verbose_name='Período'
    )
    objetivos_generales = models.TextField(verbose_name='Objetivos Generales')
    objetivos_especificos = models.TextField(
        blank=True, verbose_name='Objetivos Específicos'
    )
    contenidos = models.TextField(verbose_name='Contenidos / Programa')
    metodologia = models.TextField(
        blank=True, verbose_name='Metodología de Enseñanza'
    )
    evaluacion = models.TextField(
        blank=True, verbose_name='Sistema de Evaluación'
    )
    bibliografia = models.TextField(blank=True, verbose_name='Bibliografía')
    cronograma = models.TextField(
        blank=True, verbose_name='Cronograma Tentativo'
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
        verbose_name = 'Planificación Anual'
        verbose_name_plural = 'Planificaciones Anuales'
        ordering = ['-anio', '-periodo']
        unique_together = ['cargo', 'asignatura', 'anio', 'periodo']

    def __str__(self):
        return (
            f"Planif. — {self.cargo.docente} — "
            f"{self.asignatura} — {self.anio}"
        )

    @property
    def puede_editar(self):
        return self.estado in [self.Estado.BORRADOR, self.Estado.RECHAZADA]

    def presentar(self):
        self.estado = self.Estado.PRESENTADA
        self.fecha_presentacion = timezone.now()
        self.save()
