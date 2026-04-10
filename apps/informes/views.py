from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.docentes.models import Cargo
from .forms import InformeActividadesForm
from .models import InformeActividades


def _get_cargos(user):
    if user.tiene_perfil_docente:
        return Cargo.objects.filter(docente=user.docente, estado='AC')
    return Cargo.objects.none()


@login_required
def lista(request):
    if request.user.es_admin_secretaria or request.user.is_staff:
        items = InformeActividades.objects.all().select_related('cargo__docente')
    elif request.user.tiene_perfil_docente:
        items = InformeActividades.objects.filter(
            cargo__docente=request.user.docente
        )
    else:
        items = InformeActividades.objects.none()
    return render(request, 'informes/lista.html', {'items': items})


@login_required
def crear(request):
    cargos = _get_cargos(request.user)
    if not cargos.exists():
        messages.error(request, 'No tiene cargos activos.')
        return redirect('informes:lista')

    if request.method == 'POST':
        form = InformeActividadesForm(request.POST, cargos=cargos)
        if form.is_valid():
            obj = form.save()
            messages.success(request, 'Informe creado.')
            return redirect('informes:detalle', pk=obj.pk)
    else:
        form = InformeActividadesForm(cargos=cargos)

    return render(request, 'informes/form.html', {
        'form': form, 'titulo': 'Nuevo Informe de Actividades'
    })


@login_required
def detalle(request, pk):
    obj = get_object_or_404(InformeActividades, pk=pk)

    if (request.user.es_admin_secretaria or request.user.is_staff) and request.method == 'POST':
        accion = request.POST.get('accion')
        obj.observaciones_admin = request.POST.get('observaciones_admin', '')
        if accion == 'aprobar':
            obj.estado = InformeActividades.Estado.APROBADO
            messages.success(request, 'Informe aprobado.')
        elif accion == 'rechazar':
            obj.estado = InformeActividades.Estado.RECHAZADO
            messages.warning(request, 'Informe rechazado.')
        obj.save()
        return redirect('informes:detalle', pk=pk)

    return render(request, 'informes/detalle.html', {'obj': obj})


@login_required
def editar(request, pk):
    obj = get_object_or_404(InformeActividades, pk=pk)
    if not obj.puede_editar:
        messages.error(request, 'No se puede editar en el estado actual.')
        return redirect('informes:detalle', pk=pk)

    cargos = _get_cargos(request.user)
    if request.method == 'POST':
        form = InformeActividadesForm(request.POST, instance=obj, cargos=cargos)
        if form.is_valid():
            form.save()
            messages.success(request, 'Informe actualizado.')
            return redirect('informes:detalle', pk=pk)
    else:
        form = InformeActividadesForm(instance=obj, cargos=cargos)

    return render(request, 'informes/form.html', {
        'form': form, 'titulo': 'Editar Informe de Actividades', 'obj': obj
    })


@login_required
def presentar(request, pk):
    obj = get_object_or_404(InformeActividades, pk=pk)
    if obj.estado != InformeActividades.Estado.BORRADOR:
        messages.error(request, 'Solo borradores pueden presentarse.')
    else:
        obj.presentar()
        messages.success(request, 'Informe presentado.')
    return redirect('informes:detalle', pk=pk)
