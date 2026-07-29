"""
Tests para registro_funciones.py
Prueba los envoltorios y la lógica de parseo de argumentos.
"""

import sys
import os

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from registro_funciones import (
    CATALOGO,
    obtener_por_categoria,
    envoltorio_diferenciador,
    envoltorio_buscar_web,
    envoltorio_respaldo,
)


class TestCatalogo:
    """Pruebas sobre el catálogo de funciones"""

    def test_catalogo_no_vacio(self):
        """El catálogo debe tener funciones registradas"""
        assert len(CATALOGO) > 0, "El catálogo no debería estar vacío"

    def test_catalogo_tiene_campos_requeridos(self):
        """Cada función debe tener los campos mínimos"""
        for nombre, info in CATALOGO.items():
            assert "funcion" in info, f"{nombre} no tiene 'funcion'"
            assert "necesita_entrada" in info, f"{nombre} no tiene 'necesita_entrada'"
            assert "descripcion" in info, f"{nombre} no tiene 'descripcion'"
            assert "categoria" in info, f"{nombre} no tiene 'categoria'"

    def test_categorias_definidas(self):
        """Todas las categorías deben estar en COLORES_CATEGORIA"""
        categorias = obtener_por_categoria()
        categorias_validas = {"Texto", "Busqueda", "Voz", "Multimedia", "Sistema", "Analisis"}
        for cat in categorias:
            assert cat in categorias_validas, f"Categoría '{cat}' no está en las válidas"

    def test_obtener_por_categoria_estructura(self):
        """obtener_por_categoria debe devolver dict con listas"""
        categorias = obtener_por_categoria()
        for cat, funciones in categorias.items():
            assert isinstance(funciones, list), f"{cat} no es una lista"
            for nombre, info in funciones:
                assert isinstance(nombre, str)
                assert isinstance(info, dict)


class TestEnvoltorioDiferenciador:
    """Pruebas para el envoltorio del diferenciador"""

    def test_sin_separador(self):
        """Sin ||| debe devolver mensaje de error"""
        resultado = envoltorio_diferenciador("texto unico")
        assert "Error" in resultado
        assert "|||" in resultado

    def test_con_separador(self):
        """Con ||| debe intentar comparar (puede fallar por API key)"""
        resultado = envoltorio_diferenciador("hola|||mundo")
        # Puede fallar por falta de API key, pero no debe crashear
        assert resultado is not None


class TestEnvoltorioBuscarWeb:
    """Pruebas para el envoltorio de búsqueda web"""

    def test_sin_motor_especificado(self):
        """Sin ||| debe usar Google por defecto"""
        resultado = envoltorio_buscar_web("python tutorial")
        assert "python tutorial" in resultado
        assert "google" in resultado

    def test_con_motor_youtube(self):
        """Con youtube||| debe parsear correctamente"""
        resultado = envoltorio_buscar_web("youtube|||musica relajante")
        assert "musica relajante" in resultado
        assert "youtube" in resultado

    def test_con_motor_personalizado(self):
        """Con motor personalizado debe parsear correctamente"""
        resultado = envoltorio_buscar_web("bing|||noticias hoy")
        assert "noticias hoy" in resultado
        assert "bing" in resultado


class TestEnvoltorioRespaldo:
    """Pruebas para el envoltorio de respaldo"""

    def test_sin_separador(self):
        """Sin ||| debe devolver mensaje de error"""
        resultado = envoltorio_respaldo("ruta_unica")
        assert "Error" in resultado
        assert "|||" in resultado

    def test_con_separador_ruta_inexistente(self):
        """Con ||| y ruta que no existe debe devolver mensaje de error"""
        resultado = envoltorio_respaldo("C:\\inexistente|||C:\\otra")
        assert "Error" in resultado
        assert "no existe" in resultado


class TestCatalogoConsistencia:
    """Pruebas de consistencia del catálogo"""

    def test_descripciones_no_vacias(self):
        """Todas las funciones deben tener descripción"""
        for nombre, info in CATALOGO.items():
            desc = info.get("descripcion", "")
            assert desc.strip(), f"{nombre} tiene descripción vacía"

    def test_funciones_importables(self):
        """Las funciones referenciadas deben ser callables"""
        for nombre, info in CATALOGO.items():
            func = info["funcion"]
            assert callable(func), f"{nombre}: {func} no es callable"

    def test_etiquetas_entrada_para_las_que_necesitan(self):
        """Las funciones que necesitan entrada deben tener etiqueta"""
        for nombre, info in CATALOGO.items():
            if info["necesita_entrada"]:
                assert "etiqueta_entrada" in info, (
                    f"{nombre} necesita entrada pero no tiene 'etiqueta_entrada'"
                )
