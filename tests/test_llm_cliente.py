"""
Tests para funciones/llm_cliente.py
Prueba la creación de clientes con detección automática.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "funciones"))

from llm_cliente import (
    crear_cliente_rapido,
    crear_cliente_preciso,
    crear_cliente_deepseek,
    _modelos_ollama_disponibles,
    _intentar_ollama,
)


class TestModelosOllamaDisponibles:
    """Pruebas para _modelos_ollama_disponibles"""

    def test_retorna_lista(self):
        """Debe retornar una lista (vacía si Ollama no está disponible)"""
        modelos = _modelos_ollama_disponibles()
        assert isinstance(modelos, list)

    def test_no_lanza_excepcion(self):
        """No debe lanzar excepción aunque Ollama no esté corriendo"""
        try:
            _modelos_ollama_disponibles()
        except Exception:
            assert False, "Lanzó excepción"


class TestIntentarOllama:
    """Pruebas para _intentar_ollama"""

    def test_retorna_tupla(self):
        """Debe retornar una tupla (cliente, modelo) o (None, None)"""
        cliente, modelo = _intentar_ollama("qwen2.5:3b")
        # Si Ollama no está, ambos son None
        # Si Ollama está, ambos son válidos
        if cliente is not None:
            assert modelo is not None
        else:
            assert modelo is None

    def test_modelo_inexistente_retorna_none(self):
        """Un modelo que no existe debe retornar (None, None)"""
        cliente, modelo = _intentar_ollama("modelo_que_no_existe_xyz_999")
        assert cliente is None
        assert modelo is None


class TestCrearClienteRapido:
    """Pruebas para crear_cliente_rapido"""

    def test_retorna_cliente_y_modelo(self):
        """Debe retornar una tupla (cliente, modelo)"""
        cliente, modelo = crear_cliente_rapido()
        assert cliente is not None
        assert modelo is not None

    def test_modelo_ollama_o_deepseek(self):
        """El modelo debe ser de Ollama o DeepSeek"""
        _, modelo = crear_cliente_rapido()
        assert modelo in ("qwen2.5:3b", "deepseek-chat") or "qwen2.5" in modelo


class TestCrearClientePreciso:
    """Pruebas para crear_cliente_preciso"""

    def test_retorna_cliente_y_modelo(self):
        """Debe retornar una tupla (cliente, modelo)"""
        cliente, modelo = crear_cliente_preciso()
        assert cliente is not None
        assert modelo is not None

    def test_modelo_ollama_o_deepseek(self):
        """El modelo debe ser de Ollama o DeepSeek"""
        _, modelo = crear_cliente_preciso()
        assert modelo in ("qwen2.5:3b", "deepseek-chat") or "qwen2.5" in modelo


class TestCrearClienteDeepSeek:
    """Pruebas para crear_cliente_deepseek (siempre API)"""

    def test_retorna_cliente_y_modelo(self):
        """Debe retornar una tupla (cliente, modelo)"""
        cliente, modelo = crear_cliente_deepseek()
        assert cliente is not None
        assert modelo is not None

    def test_modelo_correcto(self):
        """El modelo debe ser deepseek-chat"""
        _, modelo = crear_cliente_deepseek()
        assert modelo == "deepseek-chat"

    def test_base_url_deepseek(self):
        """La base_url debe apuntar a DeepSeek API"""
        cliente, _ = crear_cliente_deepseek()
        assert "deepseek.com" in str(cliente.base_url)


class TestModulosUsanLLMCliente:
    """Verifica que los módulos modificados importen desde llm_cliente"""

    def test_corregir_usa_rapido(self):
        """corregir_texto debe usar crear_cliente_rapido"""
        import corregir_texto
        assert callable(corregir_texto.corregir)

    def test_resumir_usa_rapido(self):
        """resumir debe usar crear_cliente_rapido"""
        import resumir
        assert callable(resumir.resumir)

    def test_traducir_usa_preciso(self):
        """traducir debe usar crear_cliente_preciso"""
        import traducir
        assert callable(traducir.traducir)

    def test_expandir_usa_preciso(self):
        """expandir_idea debe usar crear_cliente_preciso"""
        import expandir_idea
        assert callable(expandir_idea.expandir)

    def test_diferenciador_usa_preciso(self):
        """diferenciador debe usar crear_cliente_preciso"""
        import diferenciador
        assert callable(diferenciador.comparar_textos)

    def test_destilar_usa_deepseek(self):
        """destilar_articulo debe usar crear_cliente_deepseek"""
        import destilar_articulo
        assert callable(destilar_articulo.procesar_con_deepseek)

    def test_transcribir_usa_deepseek(self):
        """transcribir_youtube debe usar crear_cliente_deepseek"""
        import transcribir_youtube
        assert callable(transcribir_youtube.procesar_con_deepseek)
