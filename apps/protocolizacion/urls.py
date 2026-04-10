from django.urls import path
from . import views

app_name = 'protocolizacion'

urlpatterns = [
    path('', views.lista, name='lista'),
    path('nueva/', views.crear, name='crear'),
    path('<int:pk>/', views.detalle, name='detalle'),
    path('<int:pk>/editar/', views.editar, name='editar'),
    path('<int:pk>/presentar/', views.presentar, name='presentar'),
    path('ajax/planes/', views.planes_por_carrera, name='planes_por_carrera'),
]
