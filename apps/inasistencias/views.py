from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.docentes.models import Cargo
from .forms import SolicitudInasistenciaForm
from .models import SolicitudInasistencia


def _get_cargos(user):
    if user.tiene_perfil_docente:
        return Cargo.objects.filter(docente=user.docente, estado='AC')
    return Cargo.objects.none()


@login_required
def lista(request):
    if request.user.es_admin_secretaria or request.user.is_staff:
        items = SolicitudInasistencia.objects.all().select_related('cargo__docente')
    elif request.user.tiene_perfil_docente:
        items = SolicitudInasistencia.objects.filter(cargo__docente=request.user.docente)
    else:
        items = SolicitudInasistencia.objects.none()
    return render(request, 'inasistencias/lista.html', {'items': items})


@login_required
def crear(request):
    cargos = _get_cargos(request.user)
    if not cargos.exists():
        messages.error(request, 'No tiene cargos activos.')
        return redirect('inasistencias:lista')

    if request.method == 'POST':
        form = SolicitudInasistenciaForm(request.POST, request.FILES, cargos=cargos)
        if form.is_valid():
            obj = form.save()
            messages.success(request, 'Solicitud enviada.')
            return redirect('inasistencias:detalle', pk=obj.pk)
    else:
        form = SolicitudInasistenciaForm(cargos=cargos)

    return render(request, 'inasistencias/form.html', {
        'form': form, 'titulo': 'Nueva Solicitud de Inasistencia'
    })


@login_required
def detalle(request, pk):
    obj = get_object_or_404(SolicitudInasistencia, pk=pk)

    if (request.user.es_admin_secretaria or request.user.is_staff) and request.method == 'POST':
        accion = request.POST.get('accion')
        obj.observaciones_admin = request.POST.get('observaciones_admin', '')
        if accion == 'justificar':
            obj.estado = SolicitudInasistencia.Estado.JUSTIFICADA
            messages.success(request, 'Inasistencia justificada.')
        elif accion == 'rechazar':
            obj.estado = SolicitudInasistencia.Estado.RECHAZADA
            messages.warning(request, 'Solicitud rechazada.')
        obj.save()
        return redirect('inasistencias:detalle', pk=pk)

    return render(request, 'inasistencias/detalle.html', {'obj': obj})
