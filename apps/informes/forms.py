from django import forms
from .models import InformeActividades


class InformeActividadesForm(forms.ModelForm):
    class Meta:
        model = InformeActividades
        fields = [
            'cargo', 'anio', 'periodo',
            'actividades_docencia', 'actividades_investigacion',
            'actividades_extension', 'actividades_institucionales',
            'otras_actividades', 'observaciones_docente',
        ]
        widgets = {
            'cargo': forms.Select(attrs={'class': 'form-select'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control', 'min': 2000, 'max': 2100}),
            'periodo': forms.Select(attrs={'class': 'form-select'}),
            'actividades_docencia': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'actividades_investigacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'actividades_extension': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'actividades_institucionales': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'otras_actividades': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'observaciones_docente': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, cargos=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cargos is not None:
            self.fields['cargo'].queryset = cargos
