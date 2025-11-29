from django.shortcuts import get_object_or_404, render, redirect
from .models import Tema, Ejercicio, Intento
from .forms import AnalisisCodigoForm
from . import ia_analyzer


def home(request):
    temas = Tema.objects.all()
    return render(request, "curso/home.html", {"temas": temas})


def temas_lista(request):
    temas = Tema.objects.all()
    return render(request, "curso/temas_lista.html", {"temas": temas})


def tema_detalle(request, slug):
    tema = get_object_or_404(Tema, slug=slug)
    ejercicios = tema.ejercicios.all()
    return render(request, "curso/tema_detalle.html", {
        "tema": tema,
        "ejercicios": ejercicios,
    })


def ejercicio_detalle(request, pk):
    ejercicio = get_object_or_404(Ejercicio, pk=pk)
    analysis_result = None

    if request.method == "POST":
        form = AnalisisCodigoForm(request.POST)
        if form.is_valid():
            codigo = form.cleaned_data["codigo"]
            analysis_result = ia_analyzer.analizar_codigo(codigo, ejercicio)

            # Guardar intento
            Intento.objects.create(
                ejercicio=ejercicio,
                codigo_fuente=codigo,
                feedback_general=analysis_result.comentario_general,
                aceptado=analysis_result.codigo_aceptable,
            )
    else:
        form = AnalisisCodigoForm()

    return render(request, "curso/ejercicio_detalle.html", {
        "ejercicio": ejercicio,
        "form": form,
        "analysis_result": analysis_result,
    })