from django.urls import path
from . import views

app_name = 'curso'

urlpatterns = [
    path("", views.home, name="home"),
    path("temas/", views.temas_lista, name="temas_lista"),
    path("temas/<slug:slug>/", views.tema_detalle, name="tema_detalle"),
    path("ejercicios/<int:pk>/", views.ejercicio_detalle, name="ejercicio_detalle"),
    path("desempeno/", views.desempeno_sesion, name="desempeno"),
    path("desempeno/limpiar/", views.limpiar_desempeno, name="limpiar_desempeno"),

]
