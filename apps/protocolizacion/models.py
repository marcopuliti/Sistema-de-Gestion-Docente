from django.db import models
from django.utils import timezone


class Protocolizacion(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = 'BO', 'Borrador'
        PRESENTADA = 'PR', 'Presentada'
        APROBADA = 'AP', 'Aprobada'
        RECHAZADA = 'RE', 'Rechazada'

    class Periodo(models.TextChoices):
        PRIMER_CUATRIMESTRE = '1C', '1º Cuatrimestre'
        SEGUNDO_CUATRIMESTRE = '2C', '2º Cuatrimestre'
        ANUAL = 'AN', 'Anual'

    # ── I - Oferta Académica ──────────────────────────────────────
    cargo = models.ForeignKey(
        'docentes.Cargo', on_delete=models.CASCADE,
        related_name='protocolizaciones', verbose_name='Cargo'
    )
    asignatura = models.ForeignKey(
        'docentes.Asignatura', on_delete=models.PROTECT,
        verbose_name='Materia'
    )
    carrera = models.ForeignKey(
        'docentes.Carrera', on_delete=models.PROTECT,
        verbose_name='Carrera', null=True, blank=True
    )
    plan = models.ForeignKey(
        'docentes.PlanEstudio', on_delete=models.PROTECT,
        verbose_name='Plan de Estudio', null=True, blank=True
    )
    anio = models.IntegerField(verbose_name='Año')
    periodo = models.CharField(
        max_length=2, choices=Periodo.choices,
        default=Periodo.PRIMER_CUATRIMESTRE, verbose_name='Período'
    )

    # ── III - Características del Curso ──────────────────────────
    hs_teorico_practico = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        verbose_name='Teórico/Práctico (hs/semana)'
    )
    hs_teoricas = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        verbose_name='Teóricas (hs/semana)'
    )
    hs_practicas_aula = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        verbose_name='Prácticas de Aula (hs/semana)'
    )
    hs_lab_campo = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        verbose_name='Práct. de lab/camp/Resid/PIP etc. (hs/semana)'
    )
    hs_total = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        verbose_name='Total (hs/semana)'
    )
    tipificacion = models.CharField(
        max_length=200, blank=True, verbose_name='Tipificación',
        help_text='Ej: C - Teoría con prácticas de aula'
    )
    periodo_tipificacion = models.CharField(
        max_length=50, blank=True, verbose_name='Período (tipificación)'
    )
    duracion_desde = models.DateField(null=True, blank=True, verbose_name='Desde')
    duracion_hasta = models.DateField(null=True, blank=True, verbose_name='Hasta')
    cantidad_semanas = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name='Cantidad de Semanas'
    )
    cantidad_horas = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name='Cantidad en Horas'
    )

    # ── IV-XIV - Contenidos textuales ─────────────────────────────
    fundamentacion = models.TextField(
        blank=True, verbose_name='IV - Fundamentación'
    )
    objetivos = models.TextField(
        blank=True, verbose_name='V - Objetivos / Resultados de Aprendizaje'
    )
    contenidos = models.TextField(
        blank=True, verbose_name='VI - Contenidos'
    )
    plan_trabajos_practicos = models.TextField(
        blank=True, verbose_name='VII - Plan de Trabajos Prácticos'
    )
    regimen_aprobacion = models.TextField(
        blank=True, verbose_name='VIII - Régimen de Aprobación'
    )
    bibliografia_basica = models.TextField(
        blank=True, verbose_name='IX - Bibliografía Básica'
    )
    bibliografia_complementaria = models.TextField(
        blank=True, verbose_name='X - Bibliografía Complementaria'
    )
    resumen_objetivos = models.TextField(
        blank=True, verbose_name='XI - Resumen de Objetivos'
    )
    resumen_programa = models.TextField(
        blank=True, verbose_name='XII - Resumen del Programa'
    )
    imprevistos = models.TextField(
        blank=True, verbose_name='XIII - Imprevistos',
        default='Toda modificación será acordada y comunicada con el estudiante e informada a Secretaría Académica.'
    )
    otros = models.TextField(
        blank=True, verbose_name='XIV - Otros'
    )

    # ── Control ───────────────────────────────────────────────────
    observaciones_admin = models.TextField(
        blank=True, verbose_name='Observaciones de Secretaría'
    )
    estado = models.CharField(
        max_length=2, choices=Estado.choices,
        default=Estado.BORRADOR, verbose_name='Estado'
    )
    fecha_presentacion = models.DateTimeField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Protocolización de Curso'
        verbose_name_plural = 'Protocolizaciones de Cursos'
        ordering = ['-anio', '-creado_en']
        unique_together = ['cargo', 'asignatura', 'anio', 'periodo']

    def __str__(self):
        return (
            f"Protocolización — {self.cargo.docente} — "
            f"{self.asignatura} — {self.anio} {self.get_periodo_display()}"
        )

    @property
    def carrera_nombre(self):
        return self.carrera.nombre if self.carrera else '—'

    @property
    def plan_codigo(self):
        return str(self.plan) if self.plan else '—'

    @property
    def puede_editar(self):
        return self.estado in [self.Estado.BORRADOR, self.Estado.RECHAZADA]

    @property
    def puede_presentar(self):
        return self.estado == self.Estado.BORRADOR

    def presentar(self):
        self.estado = self.Estado.PRESENTADA
        self.fecha_presentacion = timezone.now()
        self.save()


class MiembroEquipo(models.Model):
    class Funcion(models.TextChoices):
        PROF_RESPONSABLE = 'PR', 'Prof. Responsable'
        RESP_PRACTICO = 'RP', 'Responsable de Práctico'
        PROF_ADJUNTO = 'PA', 'Prof. Adjunto'
        JTP = 'JT', 'Jefe de Trabajos Prácticos'
        AYUDANTE = 'AY', 'Ayudante'
        OTRO = 'OT', 'Otro'

    protocolizacion = models.ForeignKey(
        Protocolizacion, on_delete=models.CASCADE,
        related_name='equipo_docente', verbose_name='Protocolización'
    )
    docente_nombre = models.CharField(
        max_length=200, verbose_name='Docente',
        help_text='Apellido, Nombre'
    )
    funcion = models.CharField(
        max_length=2, choices=Funcion.choices,
        default=Funcion.PROF_RESPONSABLE, verbose_name='Función'
    )
    cargo = models.CharField(
        max_length=100, blank=True, verbose_name='Cargo',
        help_text='Ej: P.Asoc Exc, JTP Semi'
    )
    dedicacion = models.CharField(
        max_length=100, blank=True, verbose_name='Dedicación',
        help_text='Ej: 40 Hs, 20 Hs'
    )
    orden = models.PositiveSmallIntegerField(default=1)

    class Meta:
        verbose_name = 'Miembro del Equipo Docente'
        verbose_name_plural = 'Equipo Docente'
        ordering = ['orden', 'funcion']

    def __str__(self):
        return f"{self.docente_nombre} — {self.get_funcion_display()}"
