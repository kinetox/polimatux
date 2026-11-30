"""Catálogo de funciones centradas en la bóveda de Obsidian."""

import os
import sys


FUNCIONES_DIR = os.path.join(os.path.dirname(__file__), "funciones")
if FUNCIONES_DIR not in sys.path:
    sys.path.insert(0, FUNCIONES_DIR)


def envoltorio_consultar_mnemosfera(termino):
    from consultar_mnemosfera import buscar_notas

    resultados = buscar_notas(termino)
    if not resultados:
        return f"No encontré notas con '{termino}' en el título ni en sus palabras clave."

    salida = f"Encontré {len(resultados)} nota(s) para '{termino}':\n\n"
    for numero, nota in enumerate(resultados[:10], 1):
        detalles = []
        if nota["palabras_clave"]:
            detalles.append("palabra clave: " + ", ".join(nota["palabras_clave"]))
        if nota["coincide_nombre"]:
            detalles.append("coincide en el nombre")
        salida += f"{numero}. {nota['nombre']} — {'; '.join(detalles)}\n"
    if len(resultados) > 10:
        salida += f"\n… y {len(resultados) - 10} más."
    return salida


def envoltorio_transcribir_youtube(url):
    try:
        from transcribir_youtube import (
            extraer_id_video,
            obtener_transcripcion_cruda,
            procesar_con_deepseek,
            guardar_nota,
        )

        id_video = extraer_id_video(url)
        if not id_video:
            return "Error: no pude identificar el video en esa URL."
        transcripcion = obtener_transcripcion_cruda(id_video)
        resultado = procesar_con_deepseek(transcripcion)
        ruta = guardar_nota(resultado, url)
        return f"Transcripción completada.\nNota guardada en: {ruta}"
    except Exception as error:
        return f"Error al transcribir YouTube: {error}"


def envoltorio_destilar_articulo(fuente):
    import pyperclip
    from destilar_articulo import procesar_con_deepseek, guardar_nota

    texto_copiado = pyperclip.paste()
    if not texto_copiado.strip():
        return "Error: no hay texto en el portapapeles. Copia el artículo primero."
    resultado = procesar_con_deepseek(texto_copiado)
    ruta = guardar_nota(resultado, fuente)
    return f"Artículo destilado y guardado en:\n{ruta}"


CATALOGO = {
    "Destilar artículo web": {
        "funcion": envoltorio_destilar_articulo,
        "necesita_entrada": True,
        "etiqueta_entrada": "Copia el texto del artículo y pega su URL:",
        "descripcion": "Convierte un artículo copiado en una nota filosófica para Obsidian",
        "categoria": "Obsidian",
    },
    "Buscar en Mnemosfera (título o palabra clave)": {
        "funcion": envoltorio_consultar_mnemosfera,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe un título o palabra clave de Obsidian:",
        "descripcion": "Busca por título o por las palabras clave de los metadatos",
        "categoria": "Obsidian",
    },
    "Transcribir video de YouTube": {
        "funcion": envoltorio_transcribir_youtube,
        "necesita_entrada": True,
        "etiqueta_entrada": "Pega la URL del video de YouTube:",
        "descripcion": "Obtiene y destila la transcripción para guardarla como nota en Obsidian",
        "categoria": "Obsidian",
    },
}


def obtener_por_categoria():
    """Devuelve el catálogo organizado por categorías."""
    categorias = {}
    for nombre, info in CATALOGO.items():
        categoria = info.get("categoria", "General")
        categorias.setdefault(categoria, []).append((nombre, info))
    return categorias
