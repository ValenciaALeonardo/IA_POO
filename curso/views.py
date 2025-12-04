from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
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
                feedback_general=getattr(analysis_result, "comentario_general", ""),
                aceptado=getattr(analysis_result, "codigo_aceptable", False),
            )
            intento_sesion = {
                "ejercicio_id": ejercicio.id,
                "ejercicio_titulo": ejercicio.titulo,
                "nivel_ejercicio": ejercicio.nivel,  # BASICO / INTERMEDIO / AVANZADO
                "score": getattr(analysis_result, "score", None),
                "nivel_ia": getattr(analysis_result, "nivel", None),
                "aceptado": getattr(analysis_result, "codigo_aceptable", False),
                "fecha": timezone.now().isoformat(timespec="seconds"),
            }
            historial = request.session.get("desempeno", [])
            historial.append(intento_sesion)
            request.session["desempeno"] = historial
            request.session.modified = True

    else:
        form = AnalisisCodigoForm()

    return render(request, "curso/ejercicio_detalle.html", {
        "ejercicio": ejercicio,
        "form": form,
        "analysis_result": analysis_result,
    })

def desempeno_sesion(request):
    historial = request.session.get("desempeno", [])
    total_intentos = len(historial)
    promedio = None
    if total_intentos > 0:
        scores_validos = [h["score"] for h in historial if h.get("score") is not None]
        if scores_validos:
            promedio = sum(scores_validos) / len(scores_validos)
    nivel_sesion = None
    mensaje_sesion = ""

    if promedio is not None:
        if promedio < 60:
            nivel_sesion = "Novato"
            mensaje_sesion = "Buen inicio, sigue practicando"
        elif promedio < 85:
            nivel_sesion = "Intermedio"
            mensaje_sesion = "¡Vas muy bien! Estás desarrollando habilidades reales"
        else:
            nivel_sesion = "Experto"
            mensaje_sesion = "Impresionante, estás dominando POO"
    
    niveles = {
        "Básico": 0,
        "Intermedio": 0,
        "Avanzado": 0,
        "Sin_nivel": 0,

    }

    for h in historial:
        nivel_ia = h.get("nivel_ia")
        if nivel_ia == "Básico":
            niveles["Básico"] += 1
        elif nivel_ia == "Intermedio":
            niveles["Intermedio"] += 1
        elif nivel_ia == "Avanzado":
            niveles["Avanzado"] += 1
        else:
            niveles["Sin_nivel"] += 1

    contexto = {
        "historial": historial,
        "total_intentos": total_intentos,
        "promedio": promedio,
        "niveles": niveles,
        "nivel_sesion": nivel_sesion,
        "mensaje_sesion": mensaje_sesion,
    }

    return render(request, "curso/desempeno.html", contexto)

def limpiar_desempeno(request):
    request.session.pop("desempeno", None)
    request.session.modified = True
    return redirect("curso:desempeno")

