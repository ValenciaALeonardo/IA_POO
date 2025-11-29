from django.db import models

# Create your models here.

class Tema(models.Model):
    titulo = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    descripcion_corta = models.CharField(max_length=300, blank=True)
    contenido = models.TextField(help_text="Explicación del tema (puede ser texto o pseudo-HTML).")

    def __str__(self):
        return self.titulo
    
class Ejercicio(models.Model):
    NIVEL_CHOICES = [
        ("BASICO", "Básico"),
        ("INTERMEDIO", "Intermedio"),
        ("AVANZADO", "Avanzado"),
    ]

    tema = models.ForeignKey(Tema, on_delete=models.CASCADE, related_name="ejercicios")
    titulo = models.CharField(max_length=200)
    enunciado = models.TextField()
    nivel = models.CharField(max_length=20, choices=NIVEL_CHOICES, default="BASICO")
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titulo} ({self.tema.titulo})"

class Intento(models.Model):
    ejercicio = models.ForeignKey(Ejercicio, on_delete=models.CASCADE, related_name="intentos")
    codigo_fuente = models.TextField()
    feedback_general = models.TextField(blank=True)
    aceptado = models.BooleanField(default=False)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Intento de {self.ejercicio.titulo} en {self.creado_en:%Y-%m-%d %H:%M}"
