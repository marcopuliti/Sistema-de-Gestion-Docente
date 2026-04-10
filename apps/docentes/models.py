from django.db import models
from django.conf import settings


class Departamento(models.Model):
    nombre = models.CharField(max_length=200, unique=True, verbose_name='Nombre')

    class Meta:
        verbose_name = 'Departamento'
        verbose_name_plural = 'Departamentos'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Area(models.Model):
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    departamento = models.ForeignKey(
        Departamento, on_delete=models.CASCADE, related_name='areas'
    )

    class Meta:
        verbose_name = 'Área'
        verbose_name_plural = 'Áreas'
        ordering = ['departamento', 'nombre']
        unique_together = ['nombre', 'departamento']

    def __str__(self):
        return f"{self.nombre} ({self.departamento})"


class Asignatura(models.Model):
    nombre = models.CharField(max_length=300, verbose_name='Nombre')
    codigo = models.CharField(max_length=30, unique=True, verbose_name='Código')
    area = models.ForeignKey(
        Area, on_delete=models.PROTECT, related_name='asignaturas', null=True, blank=True
    )

    class Meta:
        verbose_name = 'Asignatura'
        verbose_name_plural = 'Asignaturas'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Docente(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='docente'
    )
    dni = models.CharField(max_length=20, unique=True, verbose_name='DNI')
    legajo = models.CharField(max_length=30, unique=True, blank=True, verbose_name='Legajo')
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    apellido = models.CharField(max_length=100, verbose_name='Apellido')
    email = models.EmailField(verbose_name='Email')
    telefono = models.CharField(max_length=50, blank=True, verbose_name='Teléfono')
    foto = models.ImageField(upload_to='docentes/fotos/', null=True, blank=True)

    # Datos adicionales para DDJJ
    cuil = models.CharField(max_length=11, blank=True, verbose_name='CUIL',
                            help_text='Solo once números sin guiones')
    cedula_identidad = models.CharField(max_length=20, blank=True, verbose_name='Cédula de Identidad Nº')
    cedula_expedida_por = models.CharField(max_length=100, blank=True, verbose_name='Expedida por')
    fecha_nacimiento = models.DateField(null=True, blank=True, verbose_name='Fecha de Nacimiento')
    domicilio_legal = models.CharField(max_length=300, blank=True, verbose_name='Domicilio Legal')
    domicilio_real_direccion = models.CharField(max_length=300, blank=True, verbose_name='Dirección (domicilio real)')
    domicilio_real_ciudad = models.CharField(max_length=100, blank=True, verbose_name='Ciudad')
    domicilio_real_provincia = models.CharField(max_length=100, blank=True, verbose_name='Provincia')

    class Meta:
        verbose_name = 'Docente'
        verbose_name_plural = 'Docentes'
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f"{self.apellido}, {self.nombre}"

    def nombre_completo(self):
        return f"{self.apellido}, {self.nombre}"


class Carrera(models.Model):
    """Carrera académica — sincronizada desde la base de datos de horarios."""
    codigo = models.CharField(max_length=20, unique=True, verbose_name='Código')
    nombre = models.CharField(max_length=300, verbose_name='Nombre')
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Carrera'
        verbose_name_plural = 'Carreras'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class PlanEstudio(models.Model):
    """Plan de estudios — sincronizado desde la base de datos de horarios."""
    carrera = models.ForeignKey(
        Carrera, on_delete=models.CASCADE,
        related_name='planes', verbose_name='Carrera'
    )
    codigo = models.CharField(max_length=20, verbose_name='Código del Plan',
                              help_text='Ej: 09/17')
    nombre = models.CharField(max_length=200, blank=True, verbose_name='Descripción')
    vigente = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Plan de Estudio'
        verbose_name_plural = 'Planes de Estudio'
        ordering = ['carrera', 'codigo']
        unique_together = ['carrera', 'codigo']

    def __str__(self):
        return f"{self.codigo}" + (f" — {self.nombre}" if self.nombre else "")


class TipoCargo(models.TextChoices):
    TITULAR = 'TIT', 'Profesor Titular'
    ASOCIADO = 'ASO', 'Profesor Asociado'
    ADJUNTO = 'ADJ', 'Profesor Adjunto'
    JTP = 'JTP', 'Jefe de Trabajos Prácticos'
    AYUDANTE1 = 'AY1', 'Ayudante de 1ra'
    AYUDANTE2 = 'AY2', 'Ayudante de 2da'
    AUXILIAR = 'AUX', 'Auxiliar Docente'


class Dedicacion(models.TextChoices):
    EXCLUSIVA = 'EX', 'Exclusiva'
    SEMI = 'SE', 'Semi-exclusiva'
    SIMPLE = 'SI', 'Simple'


class Caracter(models.TextChoices):
    EFECTIVO = 'EF', 'Efectivo'
    INTERINO = 'IN', 'Interino'
    CONTRATADO = 'CO', 'Contratado'
    SUPLENTE = 'SU', 'Suplente'


class EstadoCargo(models.TextChoices):
    ACTIVO = 'AC', 'Activo'
    INACTIVO = 'IN', 'Inactivo'
    LICENCIA = 'LI', 'En Licencia'


class Cargo(models.Model):
    docente = models.ForeignKey(
        Docente, on_delete=models.CASCADE, related_name='cargos'
    )
    tipo = models.CharField(
        max_length=3, choices=TipoCargo.choices, verbose_name='Cargo'
    )
    dedicacion = models.CharField(
        max_length=2, choices=Dedicacion.choices, verbose_name='Dedicación'
    )
    caracter = models.CharField(
        max_length=2, choices=Caracter.choices, verbose_name='Carácter'
    )
    departamento = models.ForeignKey(
        Departamento, on_delete=models.PROTECT, verbose_name='Departamento'
    )
    area = models.ForeignKey(
        Area, on_delete=models.PROTECT, verbose_name='Área'
    )
    asignaturas = models.ManyToManyField(
        Asignatura, blank=True, verbose_name='Asignaturas'
    )
    fecha_inicio = models.DateField(verbose_name='Fecha de Inicio')
    fecha_fin = models.DateField(null=True, blank=True, verbose_name='Fecha de Fin')
    estado = models.CharField(
        max_length=2, choices=EstadoCargo.choices,
        default=EstadoCargo.ACTIVO, verbose_name='Estado'
    )
    observaciones = models.TextField(blank=True, verbose_name='Observaciones')

    class Meta:
        verbose_name = 'Cargo Docente'
        verbose_name_plural = 'Cargos Docentes'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return (
            f"{self.docente} — {self.get_tipo_display()} "
            f"({self.get_dedicacion_display()}) — {self.departamento}"
        )

    def esta_activo(self):
        return self.estado == EstadoCargo.ACTIVO
