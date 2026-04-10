from django.db import models
from django.utils import timezone

# Días de la semana para las grillas horarias
DIAS = ['lun', 'mar', 'mie', 'jue', 'vie', 'sab']
DIAS_LABELS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado']


def _grilla_fields(prefix=''):
    """Genera 24 TimeFields para una grilla horaria (6 días × 2 turnos × desde/hasta)."""
    pre = f"{prefix}_" if prefix else ""
    fields = {}
    for dia in DIAS:
        for turno in ['t1', 't2']:
            for dh in ['d', 'h']:
                nombre = f"{pre}{dia}_{turno}_{dh}"
                label_dia = DIAS_LABELS[DIAS.index(dia)]
                label_dh = 'Desde' if dh == 'd' else 'Hasta'
                label_t = 'Turno 1' if turno == 't1' else 'Turno 2'
                fields[nombre] = models.TimeField(
                    null=True, blank=True,
                    verbose_name=f"{label_dia} {label_t} {label_dh}"
                )
    return fields


class DDJJCargosHorarios(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = 'BO', 'Borrador'
        PRESENTADA = 'PR', 'Presentada'
        APROBADA = 'AP', 'Aprobada'
        RECHAZADA = 'RE', 'Rechazada'

    class Periodo(models.IntegerChoices):
        ANUAL = 0, 'Anual'
        PRIMER_CUATRIMESTRE = 1, '1º Cuatrimestre'
        SEGUNDO_CUATRIMESTRE = 2, '2º Cuatrimestre'

    class TipoCargo(models.TextChoices):
        DOCENTE = 'DOC', 'Docente'
        NO_DOCENTE = 'NOD', 'No Docente'

    # ── Identificación ────────────────────────────────────────────
    cargo = models.ForeignKey(
        'docentes.Cargo', on_delete=models.CASCADE,
        related_name='ddjj_cargos_horarios', verbose_name='Cargo'
    )
    anio = models.IntegerField(verbose_name='Año')
    periodo = models.IntegerField(
        choices=Periodo.choices, default=Periodo.ANUAL, verbose_name='Período'
    )

    # ── Datos personales (snapshot al momento de la declaración) ──
    cuil = models.CharField(max_length=11, verbose_name='CUIL',
                            help_text='Solo once números sin guiones')
    cedula_identidad = models.CharField(max_length=20, blank=True,
                                        verbose_name='Cédula de Identidad Nº')
    cedula_expedida_por = models.CharField(max_length=100, blank=True,
                                           verbose_name='Expedida por')
    fecha_nacimiento = models.DateField(verbose_name='Fecha de Nacimiento')

    # ── Domicilios ────────────────────────────────────────────────
    domicilio_legal = models.CharField(max_length=300, verbose_name='Domicilio Legal (Villa Mercedes)')
    domicilio_real_direccion = models.CharField(max_length=300, blank=True,
                                                verbose_name='Dirección (domicilio real)')
    domicilio_real_ciudad = models.CharField(max_length=100, blank=True,
                                             verbose_name='Ciudad')
    domicilio_real_provincia = models.CharField(max_length=100, blank=True,
                                                verbose_name='Provincia')

    # ── Contacto ──────────────────────────────────────────────────
    telefono_contacto = models.CharField(max_length=50, verbose_name='Teléfono')
    email_contacto = models.EmailField(verbose_name='E-mail',
                                       help_text='Esta dirección será considerada DOMICILIO ELECTRÓNICO del declarante.')

    # ── Cargo principal en la Universidad ─────────────────────────
    ministerio = models.CharField(
        max_length=200,
        default='Ministerio de Capital Humano - Secretaría de Educación',
        verbose_name='Ministerio / Secretaría de Estado'
    )
    reparticion = models.CharField(
        max_length=200,
        default='Universidad Nacional de San Luis',
        verbose_name='Repartición'
    )
    fecha_ingreso_cargo = models.DateField(verbose_name='Fecha de Ingreso al Cargo')
    tipo_cargo = models.CharField(
        max_length=3, choices=TipoCargo.choices,
        default=TipoCargo.DOCENTE, verbose_name='Tipo de Cargo'
    )
    categoria = models.CharField(max_length=100, blank=True, verbose_name='Categoría')
    agrupamiento = models.CharField(max_length=100, blank=True, verbose_name='Agrupamiento')
    destino = models.CharField(max_length=200, blank=True, verbose_name='Destino')
    cargo_en_licencia = models.BooleanField(default=False, verbose_name='Cargo en Licencia')

    # ── Grilla horaria cargo principal (6 días × 2 turnos × desde/hasta) ──
    p_lun_t1_d = models.TimeField(null=True, blank=True, verbose_name='Lunes T1 Desde')
    p_lun_t1_h = models.TimeField(null=True, blank=True, verbose_name='Lunes T1 Hasta')
    p_lun_t2_d = models.TimeField(null=True, blank=True, verbose_name='Lunes T2 Desde')
    p_lun_t2_h = models.TimeField(null=True, blank=True, verbose_name='Lunes T2 Hasta')
    p_mar_t1_d = models.TimeField(null=True, blank=True, verbose_name='Martes T1 Desde')
    p_mar_t1_h = models.TimeField(null=True, blank=True, verbose_name='Martes T1 Hasta')
    p_mar_t2_d = models.TimeField(null=True, blank=True, verbose_name='Martes T2 Desde')
    p_mar_t2_h = models.TimeField(null=True, blank=True, verbose_name='Martes T2 Hasta')
    p_mie_t1_d = models.TimeField(null=True, blank=True, verbose_name='Miércoles T1 Desde')
    p_mie_t1_h = models.TimeField(null=True, blank=True, verbose_name='Miércoles T1 Hasta')
    p_mie_t2_d = models.TimeField(null=True, blank=True, verbose_name='Miércoles T2 Desde')
    p_mie_t2_h = models.TimeField(null=True, blank=True, verbose_name='Miércoles T2 Hasta')
    p_jue_t1_d = models.TimeField(null=True, blank=True, verbose_name='Jueves T1 Desde')
    p_jue_t1_h = models.TimeField(null=True, blank=True, verbose_name='Jueves T1 Hasta')
    p_jue_t2_d = models.TimeField(null=True, blank=True, verbose_name='Jueves T2 Desde')
    p_jue_t2_h = models.TimeField(null=True, blank=True, verbose_name='Jueves T2 Hasta')
    p_vie_t1_d = models.TimeField(null=True, blank=True, verbose_name='Viernes T1 Desde')
    p_vie_t1_h = models.TimeField(null=True, blank=True, verbose_name='Viernes T1 Hasta')
    p_vie_t2_d = models.TimeField(null=True, blank=True, verbose_name='Viernes T2 Desde')
    p_vie_t2_h = models.TimeField(null=True, blank=True, verbose_name='Viernes T2 Hasta')
    p_sab_t1_d = models.TimeField(null=True, blank=True, verbose_name='Sábado T1 Desde')
    p_sab_t1_h = models.TimeField(null=True, blank=True, verbose_name='Sábado T1 Hasta')
    p_sab_t2_d = models.TimeField(null=True, blank=True, verbose_name='Sábado T2 Desde')
    p_sab_t2_h = models.TimeField(null=True, blank=True, verbose_name='Sábado T2 Hasta')

    # ── Pasividades ───────────────────────────────────────────────
    pasividad_regimen = models.CharField(max_length=200, blank=True,
                                         verbose_name='Régimen')
    pasividad_causa = models.CharField(max_length=200, blank=True,
                                       verbose_name='Causa')
    pasividad_institucion = models.CharField(max_length=200, blank=True,
                                             verbose_name='Institución o Caja que lo abona')
    pasividad_desde = models.DateField(null=True, blank=True,
                                       verbose_name='Desde qué fecha')
    pasividad_estado = models.CharField(
        max_length=200, blank=True,
        verbose_name='Percibe el beneficio o ha sido suspendido'
    )

    # ── Control ───────────────────────────────────────────────────
    observaciones_docente = models.TextField(blank=True, verbose_name='Observaciones del Declarante')
    observaciones_admin = models.TextField(blank=True, verbose_name='Observaciones de Secretaría')
    estado = models.CharField(
        max_length=2, choices=Estado.choices,
        default=Estado.BORRADOR, verbose_name='Estado'
    )
    fecha_presentacion = models.DateTimeField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'DDJJ de Cargos y Horarios'
        verbose_name_plural = 'DDJJ de Cargos y Horarios'
        ordering = ['-anio', '-creado_en']
        unique_together = ['cargo', 'anio', 'periodo']

    def __str__(self):
        return (
            f"DDJJ — {self.cargo.docente} — "
            f"{self.anio} {self.get_periodo_display()}"
        )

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

    def get_grilla_principal(self):
        """Devuelve las filas de la grilla del cargo principal como lista de
        (label, [val_lun, val_mar, ...]) para el template de detalle."""
        rows = []
        for turno, t_label in [('t1', 'Turno 1'), ('t2', 'Turno 2')]:
            for dh, dh_label in [('d', 'Desde'), ('h', 'Hasta')]:
                vals = [getattr(self, f'p_{dia}_{turno}_{dh}') for dia in DIAS]
                rows.append((f'{dh_label}:', vals))
        return rows


class OtroCargo(models.Model):
    class Tipo(models.TextChoices):
        PUBLICO = 'PU', 'Universidad / Organismo Público'
        PRIVADO = 'PR', 'Sector Privado'

    ddjj = models.ForeignKey(
        DDJJCargosHorarios, on_delete=models.CASCADE,
        related_name='otros_cargos', verbose_name='DDJJ'
    )
    tipo = models.CharField(
        max_length=2, choices=Tipo.choices,
        default=Tipo.PUBLICO, verbose_name='Tipo'
    )
    orden = models.PositiveSmallIntegerField(default=1)

    # ── Datos del cargo ───────────────────────────────────────────
    # Para público
    ministerio = models.CharField(max_length=200, blank=True,
                                   verbose_name='Ministerio / Secretaría de Estado')
    reparticion = models.CharField(max_length=200, blank=True, verbose_name='Repartición')
    dependencia = models.CharField(max_length=200, blank=True,
                                   verbose_name='Dependencia / Oficina / Departamento')
    # Para privado
    empleador = models.CharField(max_length=200, blank=True, verbose_name='Empleador')

    # Comunes
    funcion = models.CharField(max_length=200, blank=True, verbose_name='Función que desempeña')
    fecha_ingreso = models.DateField(null=True, blank=True, verbose_name='Fecha de Ingreso')
    horas_semanales = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        verbose_name='Cantidad de Horas Semanales'
    )
    en_licencia = models.BooleanField(default=False, verbose_name='Cargo en Licencia')
    direccion = models.CharField(max_length=300, blank=True, verbose_name='Dirección')
    ciudad = models.CharField(max_length=100, blank=True, verbose_name='Ciudad')
    provincia = models.CharField(max_length=100, blank=True, verbose_name='Provincia')

    # ── Grilla horaria (6 días × 2 turnos × desde/hasta) ─────────
    lun_t1_d = models.TimeField(null=True, blank=True)
    lun_t1_h = models.TimeField(null=True, blank=True)
    lun_t2_d = models.TimeField(null=True, blank=True)
    lun_t2_h = models.TimeField(null=True, blank=True)
    mar_t1_d = models.TimeField(null=True, blank=True)
    mar_t1_h = models.TimeField(null=True, blank=True)
    mar_t2_d = models.TimeField(null=True, blank=True)
    mar_t2_h = models.TimeField(null=True, blank=True)
    mie_t1_d = models.TimeField(null=True, blank=True)
    mie_t1_h = models.TimeField(null=True, blank=True)
    mie_t2_d = models.TimeField(null=True, blank=True)
    mie_t2_h = models.TimeField(null=True, blank=True)
    jue_t1_d = models.TimeField(null=True, blank=True)
    jue_t1_h = models.TimeField(null=True, blank=True)
    jue_t2_d = models.TimeField(null=True, blank=True)
    jue_t2_h = models.TimeField(null=True, blank=True)
    vie_t1_d = models.TimeField(null=True, blank=True)
    vie_t1_h = models.TimeField(null=True, blank=True)
    vie_t2_d = models.TimeField(null=True, blank=True)
    vie_t2_h = models.TimeField(null=True, blank=True)
    sab_t1_d = models.TimeField(null=True, blank=True)
    sab_t1_h = models.TimeField(null=True, blank=True)
    sab_t2_d = models.TimeField(null=True, blank=True)
    sab_t2_h = models.TimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Otro Cargo'
        verbose_name_plural = 'Otros Cargos'
        ordering = ['tipo', 'orden']

    def __str__(self):
        return f"{self.get_tipo_display()} #{self.orden} — {self.ddjj}"

    def get_grilla(self):
        rows = []
        for turno, t_label in [('t1', 'Turno 1'), ('t2', 'Turno 2')]:
            for dh, dh_label in [('d', 'Desde'), ('h', 'Hasta')]:
                vals = [getattr(self, f'{dia}_{turno}_{dh}') for dia in DIAS]
                rows.append((f'{dh_label}:', vals))
        return rows
