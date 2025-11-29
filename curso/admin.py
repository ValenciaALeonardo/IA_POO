from django.contrib import admin
from .models import Tema, Ejercicio, Intento

@admin.register(Tema)
class TemaAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("titulo",)}
    list_display = ("titulo", "slug")


@admin.register(Ejercicio)
class EjercicioAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tema", "nivel", "creado_en")
    list_filter = ("tema", "nivel")


@admin.register(Intento)
class IntentoAdmin(admin.ModelAdmin):
    list_display = ("ejercicio", "aceptado", "creado_en")
    list_filter = ("aceptado", "creado_en")
