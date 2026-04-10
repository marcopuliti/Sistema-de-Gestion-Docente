from django import forms
from .models import SolicitudInasistencia


class SolicitudInasistenciaForm(forms.ModelForm):
    class Meta:
        model = SolicitudInasistencia
        fields = [
            'cargo', 'fecha_desde', 'fecha_hasta',
            'tipo_motivo', 'descripcion_motivo', 'adjunto',
        ]
        widgets = {
            'cargo': forms.Select(attrs={'class': 'form-select'}),
            'fecha_desde': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_hasta': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tipo_motivo': forms.Select(attrs={'class': 'form-select'}),
            'descripcion_motivo': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'adjunto': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, cargos=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cargos is not None:
            self.fields['cargo'].queryset = cargos
