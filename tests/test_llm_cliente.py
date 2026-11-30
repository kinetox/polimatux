"""Comprobaciones locales del cliente de DeepSeek usado por las notas."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "funciones"))

from llm_cliente import crear_cliente_deepseek


def test_cliente_deepseek_apunta_al_modelo_y_servicio_esperados():
    cliente, modelo = crear_cliente_deepseek()
    assert modelo == "deepseek-chat"
    assert "deepseek.com" in str(cliente.base_url)
