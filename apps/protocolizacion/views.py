from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from apps.docentes.models import Cargo, PlanEstudio
from .forms import ProtocolizacionForm, EquipoFormSet, ObservacionAdminForm
from .models import Protocolizacion


def _get_cargos(user):
    if user.tiene_perfil_docente:
        return Cargo.objects.filter(docente=user.docente, estado='AC')
    return Cargo.objects.none()


def _check_acceso(request, obj):
    if not (
        request.user.es_admin_secretaria or
        request.user.is_staff or
        (request.user.tiene_perfil_docente and
         obj.cargo.docente == request.user.docente)
    ):
        messages.error(request, 'Sin permiso de acceso.')
        return False
    return True


def _check_propiedad(request, obj):
    if not (
        request.user.tiene_perfil_docente and
        obj.cargo.docente == request.user.docente
    ):
        messages.error(request, 'Sin permiso para esta acción.')
        return False
    return True


@login_required
def lista(request):
    if request.user.es_admin_secretaria or request.user.is_staff:
        items = Protocolizacion.objects.all().select_related(
            'cargo__docente', 'asignatura'
        )
    elif request.user.tiene_perfil_docente:
        items = Protocolizacion.objects.filter(
            cargo__docente=request.user.docente
        ).select_related('asignatura')
    else:
        items = Protocolizacion.objects.none()
    return render(request, 'protocolizacion/lista.html', {'items': items})


@login_required
def crear(request):
    cargos = _get_cargos(request.user)
    if not cargos.exists():
        messages.error(request, 'No tiene cargos activos para crear una protocolización.')
        return redirect('protocolizacion:lista')

    if request.method == 'POST':
        form = ProtocolizacionForm(request.POST, cargos=cargos)
        formset = EquipoFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            proto = form.save()
            formset.instance = proto
            formset.save()
            messages.success(request, 'Protocolización creada exitosamente.')
            return redirect('protocolizacion:detalle', pk=proto.pk)
    else:
        anio_inicial = {}
        from django.utils import timezone
        anio_inicial = {'anio': timezone.now().year}
        form = ProtocolizacionForm(initial=anio_inicial, cargos=cargos)
        formset = EquipoFormSet()

    return render(request, 'protocolizacion/form.html', {
        'form': form,
        'formset': formset,
        'titulo': 'Nueva Protocolización de Curso',
    })


@login_required
def editar(request, pk):
    proto = get_object_or_404(Protocolizacion, pk=pk)
    if not _check_propiedad(request, proto):
        return redirect('protocolizacion:lista')

    if not proto.puede_editar:
        messages.error(request, 'Solo se pueden editar protocolizaciones en estado Borrador o Rechazada.')
        return redirect('protocolizacion:detalle', pk=pk)

    cargos = _get_cargos(request.user)

    if request.method == 'POST':
        form = ProtocolizacionForm(request.POST, instance=proto, cargos=cargos)
        formset = EquipoFormSet(request.POST, instance=proto)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Protocolización actualizada.')
            return redirect('protocolizacion:detalle', pk=pk)
    else:
        form = ProtocolizacionForm(instance=proto, cargos=cargos)
        formset = EquipoFormSet(instance=proto)

    return render(request, 'protocolizacion/form.html', {
        'form': form,
        'formset': formset,
        'titulo': 'Editar Protocolización de Curso',
        'proto': proto,
    })


@login_required
def detalle(request, pk):
    proto = get_object_or_404(Protocolizacion, pk=pk)
    if not _check_acceso(request, proto):
        return redirect('protocolizacion:lista')

    if (request.user.es_admin_secretaria or request.user.is_staff) and request.method == 'POST':
        obs_form = ObservacionAdminForm(request.POST, instance=proto)
        accion = request.POST.get('accion')
        if obs_form.is_valid():
            obs_form.save()
        if accion == 'aprobar':
            proto.estado = Protocolizacion.Estado.APROBADA
            proto.save()
            messages.success(request, 'Protocolización aprobada.')
        elif accion == 'rechazar':
            proto.estado = Protocolizacion.Estado.RECHAZADA
            proto.save()
            messages.warning(request, 'Protocolización rechazada.')
        return redirect('protocolizacion:detalle', pk=pk)

    obs_form = None
    if request.user.es_admin_secretaria or request.user.is_staff:
        obs_form = ObservacionAdminForm(instance=proto)

    equipo = list(proto.equipo_docente.all())

    return render(request, 'protocolizacion/detalle.html', {
        'proto': proto,
        'equipo': equipo,
        'obs_form': obs_form,
    })


def planes_por_carrera(request):
    """Endpoint AJAX: devuelve planes de estudio de una carrera."""
    carrera_id = request.GET.get('carrera_id')
    planes = []
    if carrera_id:
        qs = PlanEstudio.objects.filter(
            carrera_id=carrera_id, vigente=True
        ).order_by('codigo').values('id', 'codigo', 'nombre')
        planes = [
            {'id': p['id'], 'text': p['codigo'] + (' — ' + p['nombre'] if p['nombre'] else '')}
            for p in qs
        ]
    return JsonResponse({'planes': planes})


@login_required
def presentar(request, pk):
    proto = get_object_or_404(Protocolizacion, pk=pk)
    if not _check_propiedad(request, proto):
        return redirect('protocolizacion:lista')
    if not proto.puede_presentar:
        messages.error(request, 'Solo se pueden presentar protocolizaciones en estado Borrador.')
    else:
        proto.presentar()
        messages.success(request, 'Protocolización presentada exitosamente.')
    return redirect('protocolizacion:detalle', pk=pk)
