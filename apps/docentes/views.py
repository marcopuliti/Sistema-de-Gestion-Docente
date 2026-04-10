from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Cargo


@login_required
def dashboard(request):
    cargos = []
    docente = None

    if request.user.tiene_perfil_docente:
        docente = request.user.docente
        cargos = Cargo.objects.filter(
            docente=docente
        ).select_related('departamento', 'area').prefetch_related('asignaturas')

    context = {
        'docente': docente,
        'cargos': cargos,
        'cargo_activo': cargos.filter(estado='AC').first() if cargos else None,
    }
    return render(request, 'dashboard.html', context)
