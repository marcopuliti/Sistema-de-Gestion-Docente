from django import forms
from .models import PlanificacionAnual


class PlanificacionAnualForm(forms.ModelForm):
    class Meta:
        model = PlanificacionAnual
        fields = [
            'cargo', 'asignatura', 'anio', 'periodo',
            'objetivos_generales', 'objetivos_especificos',
            'contenidos', 'metodologia', 'evaluacion',
            'bibliografia', 'cronograma', 'observaciones_docente',
        ]
        widgets = {
            'cargo': forms.Select(attrs={'class': 'form-select'}),
            'asignatura': forms.Select(attrs={'class': 'form-select'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control', 'min': 2000, 'max': 2100}),
            'periodo': forms.Select(attrs={'class': 'form-select'}),
            'objetivos_generales': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'objetivos_especificos': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'contenidos': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
            'metodologia': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'evaluacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'bibliografia': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'cronograma': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'observaciones_docente': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, cargos=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cargos is not None:
            self.fields['cargo'].queryset = cargos
            asignaturas_ids = cargos.values_list('asignaturas', flat=True)
            from apps.docentes.models import Asignatura
            self.fields['asignatura'].queryset = Asignatura.objects.filter(
                id__in=asignaturas_ids
            )
