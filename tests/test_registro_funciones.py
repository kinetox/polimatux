"""Comprobaciones del catálogo integrado con Obsidian."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from registro_funciones import CATALOGO, obtener_por_categoria


def test_catalogo_contiene_solo_funciones_de_obsidian():
    assert set(CATALOGO) == {
        "Destilar artículo web",
        "Buscar en Mnemosfera (título o palabra clave)",
        "Transcribir video de YouTube",
    }


def test_funciones_tienen_datos_de_interfaz():
    for nombre, info in CATALOGO.items():
        assert callable(info["funcion"]), nombre
        assert info["necesita_entrada"] is True
        assert info["etiqueta_entrada"].strip()
        assert info["descripcion"].strip()
        assert info["categoria"] == "Obsidian"


def test_catalogo_se_agrupa_en_categoria_obsidian():
    categorias = obtener_por_categoria()
    assert set(categorias) == {"Obsidian"}
    assert len(categorias["Obsidian"]) == 3
