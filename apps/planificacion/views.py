from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.docentes.models import Cargo
from .forms import PlanificacionAnualForm
from .models import PlanificacionAnual


def _get_cargos(user):
    if user.tiene_perfil_docente:
        return Cargo.objects.filter(docente=user.docente, estado='AC')
    return Cargo.objects.none()


@login_required
def lista(request):
    if request.user.es_admin_secretaria or request.user.is_staff:
        items = PlanificacionAnual.objects.all().select_related(
            'cargo__docente', 'asignatura'
        )
    elif request.user.tiene_perfil_docente:
        items = PlanificacionAnual.objects.filter(
            cargo__docente=request.user.docente
        ).select_related('asignatura')
    else:
        items = PlanificacionAnual.objects.none()
    return render(request, 'planificacion/lista.html', {'items': items})


@login_required
def crear(request):
    cargos = _get_cargos(request.user)
    if not cargos.exists():
        messages.error(request, 'No tiene cargos activos.')
        return redirect('planificacion:lista')

    if request.method == 'POST':
        form = PlanificacionAnualForm(request.POST, cargos=cargos)
        if form.is_valid():
            obj = form.save()
            messages.success(request, 'Planificación creada.')
            return redirect('planificacion:detalle', pk=obj.pk)
    else:
        form = PlanificacionAnualForm(cargos=cargos)

    return render(request, 'planificacion/form.html', {
        'form': form, 'titulo': 'Nueva Planificación Anual'
    })


@login_required
def detalle(request, pk):
    obj = get_object_or_404(PlanificacionAnual, pk=pk)

    if (request.user.es_admin_secretaria or request.user.is_staff) and request.method == 'POST':
        accion = request.POST.get('accion')
        obs = request.POST.get('observaciones_admin', '')
        obj.observaciones_admin = obs
        if accion == 'aprobar':
            obj.estado = PlanificacionAnual.Estado.APROBADA
            messages.success(request, 'Planificación aprobada.')
        elif accion == 'rechazar':
            obj.estado = PlanificacionAnual.Estado.RECHAZADA
            messages.warning(request, 'Planificación rechazada.')
        obj.save()
        return redirect('planificacion:detalle', pk=pk)

    return render(request, 'planificacion/detalle.html', {'obj': obj})


@login_required
def editar(request, pk):
    obj = get_object_or_404(PlanificacionAnual, pk=pk)
    if not obj.puede_editar:
        messages.error(request, 'No se puede editar en el estado actual.')
        return redirect('planificacion:detalle', pk=pk)

    cargos = _get_cargos(request.user)
    if request.method == 'POST':
        form = PlanificacionAnualForm(request.POST, instance=obj, cargos=cargos)
        if form.is_valid():
            form.save()
            messages.success(request, 'Planificación actualizada.')
            return redirect('planificacion:detalle', pk=pk)
    else:
        form = PlanificacionAnualForm(instance=obj, cargos=cargos)

    return render(request, 'planificacion/form.html', {
        'form': form, 'titulo': 'Editar Planificación Anual', 'obj': obj
    })


@login_required
def presentar(request, pk):
    obj = get_object_or_404(PlanificacionAnual, pk=pk)
    if obj.estado != PlanificacionAnual.Estado.BORRADOR:
        messages.error(request, 'Solo se pueden presentar planificaciones en borrador.')
    else:
        obj.presentar()
        messages.success(request, 'Planificación presentada.')
    return redirect('planificacion:detalle', pk=pk)
