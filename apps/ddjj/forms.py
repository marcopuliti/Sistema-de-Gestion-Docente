from django import forms
from .models import DDJJCargosHorarios, OtroCargo, DIAS, DIAS_LABELS

_TIME_WIDGET = lambda: forms.TimeInput(
    attrs={'class': 'form-control form-control-sm time-input', 'type': 'time'}
)
_TIME_WIDGET_SMALL = lambda: forms.TimeInput(
    attrs={'class': 'form-control form-control-sm time-input px-1', 'type': 'time',
           'style': 'min-width:80px'}
)


class GrillaHorariaMixin:
    """
    Mixin que agrega helpers de grilla horaria para el template.
    Devuelve listas de (label, [field_lun, field_mar, ...]).
    """
    def get_grilla_rows(self, prefix=''):
        """prefix='' para OtroCargo, prefix='p' para cargo principal."""
        pre = f"{prefix}_" if prefix else ""
        rows = []
        for turno in ['t1', 't2']:
            for dh, label in [('d', 'Desde:'), ('h', 'Hasta:')]:
                fields = [self[f"{pre}{dia}_{turno}_{dh}"] for dia in DIAS]
                rows.append((label, fields))
        return rows

    def get_grilla_rows_principal(self):
        """Atajo para la grilla del cargo principal (prefix='p')."""
        return self.get_grilla_rows('p')


# ──────────────────────────────────────────────────────────────────────────────
# Formulario principal DDJJ
# ──────────────────────────────────────────────────────────────────────────────

class DDJJCargosHorariosForm(GrillaHorariaMixin, forms.ModelForm):
    class Meta:
        model = DDJJCargosHorarios
        fields = [
            # Identificación
            'cargo', 'anio', 'periodo',
            # Datos personales
            'cuil', 'cedula_identidad', 'cedula_expedida_por', 'fecha_nacimiento',
            # Domicilios
            'domicilio_legal',
            'domicilio_real_direccion', 'domicilio_real_ciudad', 'domicilio_real_provincia',
            # Contacto
            'telefono_contacto', 'email_contacto',
            # Cargo principal
            'ministerio', 'reparticion', 'fecha_ingreso_cargo', 'tipo_cargo',
            'categoria', 'agrupamiento', 'destino', 'cargo_en_licencia',
            # Grilla principal
            'p_lun_t1_d', 'p_lun_t1_h', 'p_lun_t2_d', 'p_lun_t2_h',
            'p_mar_t1_d', 'p_mar_t1_h', 'p_mar_t2_d', 'p_mar_t2_h',
            'p_mie_t1_d', 'p_mie_t1_h', 'p_mie_t2_d', 'p_mie_t2_h',
            'p_jue_t1_d', 'p_jue_t1_h', 'p_jue_t2_d', 'p_jue_t2_h',
            'p_vie_t1_d', 'p_vie_t1_h', 'p_vie_t2_d', 'p_vie_t2_h',
            'p_sab_t1_d', 'p_sab_t1_h', 'p_sab_t2_d', 'p_sab_t2_h',
            # Pasividades
            'pasividad_regimen', 'pasividad_causa', 'pasividad_institucion',
            'pasividad_desde', 'pasividad_estado',
            # Observaciones
            'observaciones_docente',
        ]
        widgets = {
            'cargo': forms.Select(attrs={'class': 'form-select'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control', 'min': 2000, 'max': 2100}),
            'periodo': forms.Select(attrs={'class': 'form-select'}),

            'cuil': forms.TextInput(attrs={'class': 'form-control',
                                           'placeholder': 'Ej: 27172477866'}),
            'cedula_identidad': forms.TextInput(attrs={'class': 'form-control'}),
            'cedula_expedida_por': forms.TextInput(attrs={'class': 'form-control',
                                                          'placeholder': 'País o provincia'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),

            'domicilio_legal': forms.TextInput(attrs={'class': 'form-control',
                                                      'placeholder': 'Calle y número'}),
            'domicilio_real_direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'domicilio_real_ciudad': forms.TextInput(attrs={'class': 'form-control'}),
            'domicilio_real_provincia': forms.TextInput(attrs={'class': 'form-control'}),

            'telefono_contacto': forms.TextInput(attrs={'class': 'form-control',
                                                        'placeholder': 'Ej: 2657-521886'}),
            'email_contacto': forms.EmailInput(attrs={'class': 'form-control'}),

            'ministerio': forms.TextInput(attrs={'class': 'form-control'}),
            'reparticion': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha_ingreso_cargo': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tipo_cargo': forms.RadioSelect(),
            'categoria': forms.TextInput(attrs={'class': 'form-control'}),
            'agrupamiento': forms.TextInput(attrs={'class': 'form-control'}),
            'destino': forms.TextInput(attrs={'class': 'form-control'}),
            'cargo_en_licencia': forms.RadioSelect(choices=[(True, 'SÍ'), (False, 'NO')]),

            # Grilla principal — timefields compactos
            **{f'p_{dia}_{t}_{dh}': _TIME_WIDGET_SMALL()
               for dia in DIAS for t in ['t1', 't2'] for dh in ['d', 'h']},

            'pasividad_regimen': forms.TextInput(attrs={'class': 'form-control'}),
            'pasividad_causa': forms.TextInput(attrs={'class': 'form-control'}),
            'pasividad_institucion': forms.TextInput(attrs={'class': 'form-control'}),
            'pasividad_desde': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'pasividad_estado': forms.TextInput(attrs={'class': 'form-control',
                                                       'placeholder': 'Percibe / Suspendido'}),

            'observaciones_docente': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, cargos=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cargos is not None:
            self.fields['cargo'].queryset = cargos
        # BooleanField as RadioSelect needs coercion
        self.fields['cargo_en_licencia'].widget = forms.RadioSelect(
            choices=[('True', 'SÍ'), ('False', 'NO')]
        )
        self.fields['cargo_en_licencia'].coerce = lambda v: v == 'True'


# ──────────────────────────────────────────────────────────────────────────────
# Formulario para otros cargos (inline formset)
# ──────────────────────────────────────────────────────────────────────────────

class OtroCargoForm(GrillaHorariaMixin, forms.ModelForm):
    class Meta:
        model = OtroCargo
        fields = [
            'tipo', 'orden',
            'ministerio', 'reparticion', 'dependencia',
            'empleador',
            'funcion', 'fecha_ingreso', 'horas_semanales',
            'en_licencia',
            'direccion', 'ciudad', 'provincia',
            # Grilla
            'lun_t1_d', 'lun_t1_h', 'lun_t2_d', 'lun_t2_h',
            'mar_t1_d', 'mar_t1_h', 'mar_t2_d', 'mar_t2_h',
            'mie_t1_d', 'mie_t1_h', 'mie_t2_d', 'mie_t2_h',
            'jue_t1_d', 'jue_t1_h', 'jue_t2_d', 'jue_t2_h',
            'vie_t1_d', 'vie_t1_h', 'vie_t2_d', 'vie_t2_h',
            'sab_t1_d', 'sab_t1_h', 'sab_t2_d', 'sab_t2_h',
        ]
        widgets = {
            'tipo': forms.HiddenInput(),
            'orden': forms.HiddenInput(),
            'ministerio': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'reparticion': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'dependencia': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'empleador': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'funcion': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'fecha_ingreso': forms.DateInput(attrs={'class': 'form-control form-control-sm',
                                                    'type': 'date'}),
            'horas_semanales': forms.NumberInput(attrs={'class': 'form-control form-control-sm',
                                                        'step': '0.5', 'min': '0'}),
            'en_licencia': forms.RadioSelect(choices=[('True', 'SÍ'), ('False', 'NO')]),
            'direccion': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'provincia': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            **{f'{dia}_{t}_{dh}': _TIME_WIDGET_SMALL()
               for dia in DIAS for t in ['t1', 't2'] for dh in ['d', 'h']},
        }


class ObservacionAdminForm(forms.ModelForm):
    class Meta:
        model = DDJJCargosHorarios
        fields = ['observaciones_admin']
        widgets = {
            'observaciones_admin': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
