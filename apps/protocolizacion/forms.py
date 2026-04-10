from django import forms
from django.forms import inlineformset_factory

from apps.docentes.models import Asignatura, Carrera, PlanEstudio
from .models import Protocolizacion, MiembroEquipo

_FC = {'class': 'form-control'}
_FS = {'class': 'form-select'}
_FC_SM = {'class': 'form-control form-control-sm'}
_FS_SM = {'class': 'form-select form-select-sm'}

EquipoFormSet = inlineformset_factory(
    Protocolizacion, MiembroEquipo,
    fields=['docente_nombre', 'funcion', 'cargo', 'dedicacion', 'orden'],
    widgets={
        'docente_nombre': forms.TextInput(attrs={**_FC_SM, 'placeholder': 'Apellido, Nombre'}),
        'funcion': forms.Select(attrs=_FS_SM),
        'cargo': forms.TextInput(attrs={**_FC_SM, 'placeholder': 'Ej: P.Asoc Exc'}),
        'dedicacion': forms.TextInput(attrs={**_FC_SM, 'placeholder': 'Ej: 40 Hs'}),
        'orden': forms.NumberInput(attrs={**_FC_SM, 'style': 'width:60px'}),
    },
    extra=1,
    max_num=10,
    can_delete=True,
)


class ProtocolizacionForm(forms.ModelForm):
    class Meta:
        model = Protocolizacion
        fields = [
            # I
            'cargo', 'asignatura', 'carrera', 'plan', 'anio', 'periodo',
            # nota: carrera y plan son FK → Select
            # III
            'hs_teorico_practico', 'hs_teoricas', 'hs_practicas_aula',
            'hs_lab_campo', 'hs_total',
            'tipificacion', 'periodo_tipificacion',
            'duracion_desde', 'duracion_hasta',
            'cantidad_semanas', 'cantidad_horas',
            # IV-XIV
            'fundamentacion', 'objetivos', 'contenidos',
            'plan_trabajos_practicos', 'regimen_aprobacion',
            'bibliografia_basica', 'bibliografia_complementaria',
            'resumen_objetivos', 'resumen_programa',
            'imprevistos', 'otros',
        ]
        widgets = {
            'cargo': forms.Select(attrs=_FS),
            'asignatura': forms.Select(attrs=_FS),
            'carrera': forms.Select(attrs={**_FS, 'id': 'id_carrera'}),
            'plan': forms.Select(attrs={**_FS, 'id': 'id_plan'}),
            'anio': forms.NumberInput(attrs={**_FC, 'min': 2000, 'max': 2100}),
            'periodo': forms.Select(attrs=_FS),

            'hs_teorico_practico': forms.NumberInput(attrs={**_FC, 'step': '0.5', 'min': '0', 'placeholder': '—'}),
            'hs_teoricas': forms.NumberInput(attrs={**_FC, 'step': '0.5', 'min': '0', 'placeholder': '—'}),
            'hs_practicas_aula': forms.NumberInput(attrs={**_FC, 'step': '0.5', 'min': '0', 'placeholder': '—'}),
            'hs_lab_campo': forms.NumberInput(attrs={**_FC, 'step': '0.5', 'min': '0', 'placeholder': '—'}),
            'hs_total': forms.NumberInput(attrs={**_FC, 'step': '0.5', 'min': '0', 'placeholder': '—'}),
            'tipificacion': forms.TextInput(attrs={**_FC, 'placeholder': 'Ej: C - Teoría con prácticas de aula'}),
            'periodo_tipificacion': forms.TextInput(attrs={**_FC, 'placeholder': 'Ej: 1º Cuatrimestre'}),
            'duracion_desde': forms.DateInput(attrs={**_FC, 'type': 'date'}),
            'duracion_hasta': forms.DateInput(attrs={**_FC, 'type': 'date'}),
            'cantidad_semanas': forms.NumberInput(attrs={**_FC, 'min': '0'}),
            'cantidad_horas': forms.NumberInput(attrs={**_FC, 'min': '0'}),

            'fundamentacion': forms.Textarea(attrs={**_FC, 'rows': 6}),
            'objetivos': forms.Textarea(attrs={**_FC, 'rows': 10}),
            'contenidos': forms.Textarea(attrs={**_FC, 'rows': 12}),
            'plan_trabajos_practicos': forms.Textarea(attrs={**_FC, 'rows': 6}),
            'regimen_aprobacion': forms.Textarea(attrs={**_FC, 'rows': 8}),
            'bibliografia_basica': forms.Textarea(attrs={**_FC, 'rows': 4}),
            'bibliografia_complementaria': forms.Textarea(attrs={**_FC, 'rows': 4}),
            'resumen_objetivos': forms.Textarea(attrs={**_FC, 'rows': 4}),
            'resumen_programa': forms.Textarea(attrs={**_FC, 'rows': 4}),
            'imprevistos': forms.Textarea(attrs={**_FC, 'rows': 3}),
            'otros': forms.Textarea(attrs={**_FC, 'rows': 3}),
        }

    def __init__(self, *args, cargos=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cargos is not None:
            self.fields['cargo'].queryset = cargos
        self.fields['asignatura'].queryset = Asignatura.objects.all().order_by('nombre')
        self.fields['carrera'].queryset = Carrera.objects.filter(activa=True).order_by('nombre')
        self.fields['carrera'].empty_label = '— Seleccionar carrera —'
        self.fields['plan'].empty_label = '— Seleccionar plan —'

        # Filtrar planes según carrera seleccionada (en edición)
        instance = kwargs.get('instance')
        if instance and instance.carrera_id:
            self.fields['plan'].queryset = PlanEstudio.objects.filter(
                carrera=instance.carrera, vigente=True
            ).order_by('codigo')
        else:
            # Si hay POST con carrera elegida
            data = args[0] if args else None
            if data and data.get('carrera'):
                try:
                    self.fields['plan'].queryset = PlanEstudio.objects.filter(
                        carrera_id=int(data['carrera']), vigente=True
                    ).order_by('codigo')
                except (ValueError, TypeError):
                    self.fields['plan'].queryset = PlanEstudio.objects.none()
            else:
                self.fields['plan'].queryset = PlanEstudio.objects.none()


class ObservacionAdminForm(forms.ModelForm):
    class Meta:
        model = Protocolizacion
        fields = ['observaciones_admin']
        widgets = {
            'observaciones_admin': forms.Textarea(attrs={**_FC, 'rows': 4}),
        }
