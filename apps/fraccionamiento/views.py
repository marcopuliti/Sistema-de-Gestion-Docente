from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.docentes.models import Cargo
from .forms import SolicitudFraccionamientoForm
from .models import SolicitudFraccionamiento


def _get_cargos(user):
    if user.tiene_perfil_docente:
        return Cargo.objects.filter(docente=user.docente, estado='AC')
    return Cargo.objects.none()


@login_required
def lista(request):
    if request.user.es_admin_secretaria or request.user.is_staff:
        items = SolicitudFraccionamiento.objects.all().select_related('cargo__docente')
    elif request.user.tiene_perfil_docente:
        items = SolicitudFraccionamiento.objects.filter(cargo__docente=request.user.docente)
    else:
        items = SolicitudFraccionamiento.objects.none()
    return render(request, 'fraccionamiento/lista.html', {'items': items})


@login_required
def crear(request):
    cargos = _get_cargos(request.user)
    if not cargos.exists():
        messages.error(request, 'No tiene cargos activos.')
        return redirect('fraccionamiento:lista')

    if request.method == 'POST':
        form = SolicitudFraccionamientoForm(request.POST, request.FILES, cargos=cargos)
        if form.is_valid():
            obj = form.save()
            messages.success(request, 'Solicitud enviada.')
            return redirect('fraccionamiento:detalle', pk=obj.pk)
    else:
        form = SolicitudFraccionamientoForm(cargos=cargos)

    return render(request, 'fraccionamiento/form.html', {
        'form': form, 'titulo': 'Nueva Solicitud de Fraccionamiento'
    })


@login_required
def detalle(request, pk):
    obj = get_object_or_404(SolicitudFraccionamiento, pk=pk)

    if (request.user.es_admin_secretaria or request.user.is_staff) and request.method == 'POST':
        accion = request.POST.get('accion')
        obj.observaciones_admin = request.POST.get('observaciones_admin', '')
        if accion == 'aprobar':
            obj.estado = SolicitudFraccionamiento.Estado.APROBADA
            messages.success(request, 'Solicitud aprobada.')
        elif accion == 'rechazar':
            obj.estado = SolicitudFraccionamiento.Estado.RECHAZADA
            messages.warning(request, 'Solicitud rechazada.')
        obj.save()
        return redirect('fraccionamiento:detalle', pk=pk)

    return render(request, 'fraccionamiento/detalle.html', {'obj': obj})
