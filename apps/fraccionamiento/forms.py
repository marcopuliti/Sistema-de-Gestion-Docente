from django import forms
from .models import SolicitudFraccionamiento


class SolicitudFraccionamientoForm(forms.ModelForm):
    class Meta:
        model = SolicitudFraccionamiento
        fields = [
            'cargo', 'fecha_desde', 'fecha_hasta',
            'horario_original', 'horario_propuesto',
            'justificacion', 'adjunto',
        ]
        widgets = {
            'cargo': forms.Select(attrs={'class': 'form-select'}),
            'fecha_desde': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_hasta': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'horario_original': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'horario_propuesto': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'justificacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'adjunto': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, cargos=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cargos is not None:
            self.fields['cargo'].queryset = cargos
