from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.accounts.urls', namespace='accounts')),
    path('docentes/', include('apps.docentes.urls', namespace='docentes')),
    path('ddjj/', include('apps.ddjj.urls', namespace='ddjj')),
    path('planificacion/', include('apps.planificacion.urls', namespace='planificacion')),
    path('informes/', include('apps.informes.urls', namespace='informes')),
    path('fraccionamiento/', include('apps.fraccionamiento.urls', namespace='fraccionamiento')),
    path('inasistencias/', include('apps.inasistencias.urls', namespace='inasistencias')),
    path('protocolizacion/', include('apps.protocolizacion.urls', namespace='protocolizacion')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
