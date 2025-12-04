import os
import json
from dataclasses import dataclass, field
from typing import List, Optional


# Intentamos importar Groq; si no está instalado, no tronamos el proyecto
try:
    from groq import Groq
except ImportError:
    Groq = None

from .models import Ejercicio


@dataclass
class AnalysisIssue:
    tipo: str
    mensaje: str
    sugerencia: str


@dataclass
class AnalysisResult:
    codigo_aceptable: bool
    problemas: List[AnalysisIssue] = field(default_factory=list)
    comentario_general: str = ""
    score: int = 0          # NUEVO
    nivel: str = "Sin nivel" # NUEVO


def _crear_cliente_groq() -> Optional["Groq"]:  # type: ignore
    """
    Crea el cliente de Groq SOLO si:
    - la librería groq está instalada
    - y existe la variable de entorno GROQ_API_KEY

    Si falta algo, devuelve None y luego usamos un análisis básico sin IA real.
    """
    if Groq is None:
        return None

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return None

    # Aquí SÍ pasamos la api_key, pero ya sabemos que no es None
    return Groq(api_key=api_key)


def _analisis_basico_sin_ia(codigo_fuente: str, ejercicio: Optional[Ejercicio] = None) -> AnalysisResult:
    """
    Analizador simple por reglas (fallback cuando no hay IA real).
    Sirve para que la plataforma siga funcionando aunque no tengas API key.
    """
    problemas: List[AnalysisIssue] = []

    # Regla 1: ¿hay al menos una clase?
    if "class " not in codigo_fuente:
        problemas.append(AnalysisIssue(
            tipo="POO",
            mensaje="No se encontró ninguna definición de clase en tu código.",
            sugerencia="Define al menos una clase usando la palabra reservada 'class NombreClase'."
        ))

    # Regla 2: ¿hay método main?
    if "public static void main" not in codigo_fuente:
        problemas.append(AnalysisIssue(
            tipo="Estructura",
            mensaje="No se encontró el método main.",
            sugerencia="Agrega un método 'public static void main(String[] args)' para ejecutar tu programa."
        ))

    # Regla 3: Encapsulamiento básico
    if "class " in codigo_fuente and "private " not in codigo_fuente:
        problemas.append(AnalysisIssue(
            tipo="Encapsulamiento",
            mensaje="No se detectaron atributos privados.",
            sugerencia="Considera declarar atributos como 'private' y acceder a ellos mediante getters y setters."
        ))

    # Regla 4: Salida por consola
    if "System.out.println" not in codigo_fuente:
        problemas.append(AnalysisIssue(
            tipo="Salida",
            mensaje="No se encontró ninguna instrucción de impresión.",
            sugerencia="Usa 'System.out.println(...)' para mostrar resultados por consola."
        ))

    codigo_aceptable = len(problemas) == 0

    if codigo_aceptable:
        comentario = "¡Buen trabajo! Tu solución cumple con las verificaciones básicas."
    else:
        comentario = (
            "Tu solución tiene algunos puntos por mejorar. Revisa las observaciones y corrige tu código."
        )
    
    score = max(0, 100 - (len(problemas) * 20))
    nivel = "Básico" if score < 60 else "Intermedio" if score < 85 else "Avanzado"

    return AnalysisResult(
        codigo_aceptable=codigo_aceptable,
        problemas=problemas,
        comentario_general=comentario + "\n\n[Modo sin IA real: usando reglas básicas.]",
        score=score,
        nivel=nivel,
    )


def analizar_codigo(codigo_fuente: str, ejercicio: Optional[Ejercicio] = None) -> AnalysisResult:
    """
    Función principal que usan tus vistas.
    - Si hay API key + librería groq -> usa IA real (Groq).
    - Si no, cae a un análisis básico sin IA.
    """

    # Intentamos crear cliente de Groq
    client = _crear_cliente_groq()

    # Si no hay cliente (sin IA real), usamos el analizador básico
    if client is None:
        return _analisis_basico_sin_ia(codigo_fuente, ejercicio)

    # --- A partir de aquí, IA REAL con Groq ---
    titulo = ejercicio.titulo if ejercicio else "(sin título)"
    enunciado = ejercicio.enunciado if ejercicio else "(sin enunciado)"

    nivel = getattr(ejercicio, "nivel", "BASICO")

    if nivel == "BASICO":
        instruccion_nivel = (
            "El ejercicio es de nivel BÁSICO. NO debes pedir constructores, "
            "getters/setters, ni patrones avanzados de POO. "
            "Concéntrate en:\n"
            "- Si el código compila.\n"
            "- Si imprime exactamente lo que pide el enunciado.\n"
            "- Errores sintácticos obvios.\n"
            "- Pequeñas mejoras de estilo (espacios, mayúsculas/minúsculas), "
            "pero SIN marcar como errores graves.\n"
            "NO inventes requisitos que el enunciado no menciona."
            "Si es programa cumple, solo felicitalo"
        )
    elif nivel == "INTERMEDIO":
        instruccion_nivel = (
            "El ejercicio es de nivel INTERMEDIO. Puedes comentar sobre buena "
            "organización de clases y métodos, y sobre un uso básico de POO "
            "(encapsulamiento, separación de responsabilidades), pero NO exijas "
            "cosas exageradas para un curso introductorio."
        )
    else:
        instruccion_nivel = (
            "El ejercicio es de nivel AVANZADO. Puedes ser más exigente con el "
            "diseño orientado a objetos, pero siempre respeta lo que pide el enunciado."
        )

    system_msg = (
        "Eres un asistente y asesor experto en Java y Programación Orientada a Objetos. "
        "Estás ayudando a un estudiante principiante que está resolviendo un ejercicio. "
        "Debes analizar su código Java y devolver retroalimentación estructurada. "
        "No inventes requisitos que el enunciado no menciona."
        "No pidas algo muy espesifico que el enunciado no menciona."
        "No sugiera como debe de llamarse una clase."
    )

    user_msg = (
        f"{instruccion_nivel}\n\n"
        "INSTRUCCIONES IMPORTANTES:\n"
        "- Analiza el código Java del estudiante.\n"
        "- Evalúa si el código cumple con lo que pide el enunciado.\n"
        "- No inventes requisitos que el enunciado no menciona.\n"
        "- Si el código cumple razonablemente el enunciado, marca "
        '"codigo_aceptable": true.\n'
        "- Señala solo problemas REALES; no menciones cosas que no afectan la consigna.\n"
        "- No critiques el hecho de que un método imprima mensajes por consola "
        "además de devolver un valor; eso es aceptable en ejercicios básicos. "
        "Si quieres sugerir una mejora (por ejemplo, solo devolver valores sin imprimir), "
        "hazlo como sugerencia leve, no como error grave.\n"
        "- Da sugerencias concretas para mejorar.\n\n"
        "RESPONDE EXCLUSIVAMENTE en JSON VÁLIDO con esta estructura (sin texto extra):\n\n"
        "{\n"
        '  \"codigo_aceptable\": true or false,\n'
        '  \"comentario_general\": \"texto breve para el estudiante\",\n'
        '  \"problemas\": [\n'
        "    {\n"
        '      \"tipo\": \"POO\" | \"Estructura\" | \"Encapsulamiento\" | \"Salida\" | \"Otro\",\n'
        '      \"mensaje\": \"descripcion del problema en lenguaje sencillo\",\n'
        '      \"sugerencia\": \"que puede hacer el estudiante para mejorar\"\n'
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"EJERCICIO:\nTítulo: {titulo}\nEnunciado: {enunciado}\n\n"
        "CÓDIGO DEL ESTUDIANTE (Java):\n\n"
        f"```java\n{codigo_fuente}\n```"
    )

    try:
        chat_completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # puedes cambiar el modelo si quieres
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
            temperature=0,
        )

        # Texto generado por el modelo
        raw_text = chat_completion.choices[0].message.content
        print("DEBUG Groq raw_text:", raw_text)

        # Intentamos parsear el JSON que mandó la IA
        data = json.loads(raw_text)

        problemas: List[AnalysisIssue] = []
        for item in data.get("problemas", []):
            problemas.append(
                AnalysisIssue(
                    tipo=item.get("tipo", "Otro"),
                    mensaje=item.get("mensaje", ""),
                    sugerencia=item.get("sugerencia", ""),
                )
            )

        score = 100 - (len(problemas) * 20)
        nivel = "Básico" if score < 60 else "Intermedio" if score < 85 else "Avanzado"

        return AnalysisResult(
            codigo_aceptable=data.get("codigo_aceptable", False),
            problemas=problemas,
            comentario_general=data.get("comentario_general", ""),
            score=score,
            nivel=nivel,
        )

    except Exception as e:
        # Si la IA truena, caemos al analizador básico y agregamos aviso
        resultado_fallback = _analisis_basico_sin_ia(codigo_fuente, ejercicio)
        resultado_fallback.comentario_general += f"\n\n[Aviso del sistema: hubo un error al usar la IA real (Groq): {e}]"
        return resultado_fallback