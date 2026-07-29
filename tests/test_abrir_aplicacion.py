"""
Tests para funciones/abrir_aplicacion.py
Prueba la lógica de parseo y búsqueda de aplicaciones.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "funciones"))

from funciones.abrir_aplicacion import (
    limpiar_nombre,
    aplicaciones_conocidas,
    buscar_ejecutable,
)


class TestLimpiarNombre:
    """Pruebas para la función limpiar_nombre"""

    def test_minusculas(self):
        """Debe convertir a minúsculas"""
        assert limpiar_nombre("Chrome") == "chrome"

    def test_espacios(self):
        """Debe limpiar espacios"""
        assert limpiar_nombre("  bloc de notas  ") == "bloc de notas"

    def test_puntuacion(self):
        """Debe quitar puntuación"""
        assert limpiar_nombre("chrome.") == "chrome"
        assert limpiar_nombre("chrome!") == "chrome"
        assert limpiar_nombre("¿chrome?") == "chrome"

    def test_puntuacion_multiple(self):
        """Debe quitar múltiples signos"""
        assert limpiar_nombre("¡chrome?!") == "chrome"

    def test_texto_vacio(self):
        """Texto vacío debe devolver vacío"""
        assert limpiar_nombre("") == ""

    def test_solo_espacios(self):
        """Solo espacios debe devolver vacío"""
        assert limpiar_nombre("   ") == ""


class TestAplicacionesConocidas:
    """Pruebas sobre el diccionario de aplicaciones"""

    def test_aplicaciones_esenciales(self):
        """Las apps más comunes deben estar en el diccionario"""
        esenciales = [
            "calculadora", "bloc de notas", "paint", "chrome",
            "firefox", "word", "excel", "spotify", "vscode",
            "obsidian", "telegram", "discord", "zoom",
        ]
        for app in esenciales:
            assert app in aplicaciones_conocidas, f"Falta '{app}' en aplicaciones_conocidas"

    def test_todas_tienen_comando(self):
        """Cada entrada debe tener un comando no vacío"""
        for nombre, comando in aplicaciones_conocidas.items():
            assert comando, f"{nombre} tiene comando vacío"
            assert isinstance(comando, str), f"{nombre} comando no es string"

    def test_no_hay_duplicados(self):
        """No debe haber nombres duplicados"""
        assert len(aplicaciones_conocidas) == len(set(aplicaciones_conocidas.keys()))

    def test_cantidad_minima(self):
        """Debe haber al menos 30 aplicaciones registradas"""
        assert len(aplicaciones_conocidas) >= 30, (
            f"Solo hay {len(aplicaciones_conocidas)} apps, se esperaban al menos 30"
        )


class TestBuscarEjecutable:
    """Pruebas para buscar_ejecutable"""

    def test_notepad_existe(self):
        """notepad.exe debe existir en System32"""
        ruta = buscar_ejecutable("notepad.exe")
        assert ruta is not None, "notepad.exe no encontrado"
        assert ruta.endswith("notepad.exe"), f"Ruta incorrecta: {ruta}"

    def test_calc_existe(self):
        """calc.exe debe existir en System32"""
        ruta = buscar_ejecutable("calc.exe")
        assert ruta is not None, "calc.exe no encontrado"
        assert ruta.endswith("calc.exe"), f"Ruta incorrecta: {ruta}"

    def test_ejecutable_inexistente(self):
        """Un ejecutable que no existe debe devolver None"""
        ruta = buscar_ejecutable("este_no_existe_12345.exe")
        assert ruta is None

    def test_case_insensitive(self):
        """La búsqueda debe ser case-insensitive"""
        ruta = buscar_ejecutable("NOTEPAD.EXE")
        assert ruta is not None
        assert ruta.endswith("notepad.exe")
