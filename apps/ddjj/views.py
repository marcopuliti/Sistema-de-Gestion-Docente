from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import inlineformset_factory
from django.shortcuts import get_object_or_404, redirect, render

from apps.docentes.models import Cargo
from .forms import DDJJCargosHorariosForm, OtroCargoForm, ObservacionAdminForm
from .models import DDJJCargosHorarios, OtroCargo, DIAS_LABELS

# Configuración fija: 2 cargos públicos + 1 privado
OTROS_CARGOS_CONFIG = [
    {'tipo': OtroCargo.Tipo.PUBLICO, 'orden': 1,
     'titulo': 'Otro Cargo en la Universidad u Otro Organismo Público'},
    {'tipo': OtroCargo.Tipo.PUBLICO, 'orden': 2,
     'titulo': 'Otro Cargo en la Universidad u Otro Organismo Público (2)'},
    {'tipo': OtroCargo.Tipo.PRIVADO, 'orden': 1,
     'titulo': 'Otro Cargo en el Sector Privado'},
]

OtroCargoFormSet = inlineformset_factory(
    DDJJCargosHorarios, OtroCargo,
    form=OtroCargoForm,
    extra=3, max_num=3, min_num=3,
    can_delete=False,
)


def _get_cargos(user):
    if user.tiene_perfil_docente:
        return Cargo.objects.filter(docente=user.docente, estado='AC')
    return Cargo.objects.none()


def _initial_otros_cargos():
    """Inicial para el formset de otros cargos."""
    return [
        {'tipo': cfg['tipo'], 'orden': cfg['orden']}
        for cfg in OTROS_CARGOS_CONFIG
    ]


def _initial_from_docente(docente, cargo):
    """Pre-rellena el formulario principal con datos del perfil."""
    initial = {}
    if docente:
        initial.update({
            'cuil': docente.cuil,
            'cedula_identidad': docente.cedula_identidad,
            'cedula_expedida_por': docente.cedula_expedida_por,
            'fecha_nacimiento': docente.fecha_nacimiento,
            'domicilio_legal': docente.domicilio_legal,
            'domicilio_real_direccion': docente.domicilio_real_direccion,
            'domicilio_real_ciudad': docente.domicilio_real_ciudad,
            'domicilio_real_provincia': docente.domicilio_real_provincia,
            'telefono_contacto': docente.telefono,
            'email_contacto': docente.email,
        })
    if cargo:
        initial.update({
            'cargo': cargo.pk,
            'fecha_ingreso_cargo': cargo.fecha_inicio,
        })
    return initial


@login_required
def lista(request):
    if request.user.es_admin_secretaria or request.user.is_staff:
        ddjjs = DDJJCargosHorarios.objects.all().select_related(
            'cargo__docente', 'cargo__departamento'
        )
    elif request.user.tiene_perfil_docente:
        ddjjs = DDJJCargosHorarios.objects.filter(
            cargo__docente=request.user.docente
        ).select_related('cargo__departamento')
    else:
        ddjjs = DDJJCargosHorarios.objects.none()
    return render(request, 'ddjj/lista.html', {'ddjjs': ddjjs})


@login_required
def crear(request):
    cargos = _get_cargos(request.user)
    if not cargos.exists():
        messages.error(request, 'No tiene cargos activos para crear una DDJJ.')
        return redirect('ddjj:lista')

    docente = getattr(request.user, 'docente', None)
    cargo_activo = cargos.first()

    if request.method == 'POST':
        form = DDJJCargosHorariosForm(request.POST, cargos=cargos)
        formset = OtroCargoFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            ddjj = form.save()
            formset.instance = ddjj
            formset.save()
            messages.success(request, 'DDJJ creada exitosamente.')
            return redirect('ddjj:detalle', pk=ddjj.pk)
    else:
        initial = _initial_from_docente(docente, cargo_activo)
        form = DDJJCargosHorariosForm(initial=initial, cargos=cargos)
        formset = OtroCargoFormSet(initial=_initial_otros_cargos())

    return render(request, 'ddjj/form.html', {
        'form': form,
        'formset': formset,
        'formset_pairs': list(zip(formset.forms, OTROS_CARGOS_CONFIG)),
        'dias_labels': DIAS_LABELS,
        'titulo': 'Nueva Declaración Jurada de Cargos y Horarios',
    })


@login_required
def detalle(request, pk):
    ddjj = get_object_or_404(DDJJCargosHorarios, pk=pk)
    _check_acceso(request, ddjj)

    if (request.user.es_admin_secretaria or request.user.is_staff) and request.method == 'POST':
        obs_form = ObservacionAdminForm(request.POST, instance=ddjj)
        accion = request.POST.get('accion')
        if obs_form.is_valid():
            obs_form.save()
        if accion == 'aprobar':
            ddjj.estado = DDJJCargosHorarios.Estado.APROBADA
            ddjj.save()
            messages.success(request, 'DDJJ aprobada.')
        elif accion == 'rechazar':
            ddjj.estado = DDJJCargosHorarios.Estado.RECHAZADA
            ddjj.save()
            messages.warning(request, 'DDJJ rechazada.')
        return redirect('ddjj:detalle', pk=pk)

    obs_form = None
    if request.user.es_admin_secretaria or request.user.is_staff:
        obs_form = ObservacionAdminForm(instance=ddjj)

    otros = list(ddjj.otros_cargos.all())

    return render(request, 'ddjj/detalle.html', {
        'ddjj': ddjj,
        'obs_form': obs_form,
        'otros': otros,
        'dias_labels': DIAS_LABELS,
    })


@login_required
def editar(request, pk):
    ddjj = get_object_or_404(DDJJCargosHorarios, pk=pk)
    _check_propiedad(request, ddjj)

    if not ddjj.puede_editar:
        messages.error(request, 'Solo se pueden editar DDJJ en estado Borrador o Rechazada.')
        return redirect('ddjj:detalle', pk=pk)

    cargos = _get_cargos(request.user)

    if request.method == 'POST':
        form = DDJJCargosHorariosForm(request.POST, instance=ddjj, cargos=cargos)
        formset = OtroCargoFormSet(request.POST, instance=ddjj)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'DDJJ actualizada.')
            return redirect('ddjj:detalle', pk=pk)
    else:
        form = DDJJCargosHorariosForm(instance=ddjj, cargos=cargos)
        formset = OtroCargoFormSet(instance=ddjj)

    return render(request, 'ddjj/form.html', {
        'form': form,
        'formset': formset,
        'formset_pairs': list(zip(formset.forms, OTROS_CARGOS_CONFIG)),
        'dias_labels': DIAS_LABELS,
        'titulo': 'Editar Declaración Jurada de Cargos y Horarios',
        'ddjj': ddjj,
    })


@login_required
def presentar(request, pk):
    ddjj = get_object_or_404(DDJJCargosHorarios, pk=pk)
    _check_propiedad(request, ddjj)
    if not ddjj.puede_presentar:
        messages.error(request, 'Solo se pueden presentar DDJJ en estado Borrador.')
    else:
        ddjj.presentar()
        messages.success(request, 'DDJJ presentada exitosamente.')
    return redirect('ddjj:detalle', pk=pk)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _check_acceso(request, ddjj):
    if not (
        request.user.es_admin_secretaria or
        request.user.is_staff or
        (request.user.tiene_perfil_docente and
         ddjj.cargo.docente == request.user.docente)
    ):
        messages.error(request, 'Sin permiso de acceso.')
        redirect('ddjj:lista')


def _check_propiedad(request, ddjj):
    if not (
        request.user.tiene_perfil_docente and
        ddjj.cargo.docente == request.user.docente
    ):
        messages.error(request, 'Sin permiso para esta acción.')
        redirect('ddjj:lista')
