"""Búsqueda local de notas por nombre y palabras clave de Obsidian."""

import os
import re
import unicodedata

import yaml


with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

RUTA_BOVEDA = config["rutas"]["boveda_obsidian"]
CARPETAS_OMITIDAS = {".obsidian", ".trash", ".git", "node_modules"}
PATRON_IDEAS_CLAVE = re.compile(
    r"^\s*\*\*(?:ideas clave|palabras clave):\*\*\s*(.*?)\s*$",
    re.IGNORECASE,
)


def _normalizar(texto):
    """Compara sin distinguir mayúsculas, minúsculas ni tildes."""
    separado = unicodedata.normalize("NFKD", str(texto).casefold())
    return "".join(caracter for caracter in separado if not unicodedata.combining(caracter))


def _como_lista(valor):
    if isinstance(valor, str):
        return [parte.strip() for parte in re.split(r"[,;]", valor) if parte.strip()]
    if isinstance(valor, (list, tuple, set)):
        return [str(parte).strip() for parte in valor if str(parte).strip()]
    return []


def _extraer_ideas_clave(texto):
    ideas = []
    for linea in texto.splitlines():
        coincidencia = PATRON_IDEAS_CLAVE.match(linea)
        if not coincidencia:
            continue
        contenido = coincidencia.group(1)
        enlaces = re.findall(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", contenido)
        elementos = enlaces or re.split(r"[,;]", contenido)
        ideas.extend(elemento.strip().strip("*_` ") for elemento in elementos if elemento.strip())
    return ideas


def _leer_palabras_clave(ruta):
    """Lee `keywords` del YAML; para notas antiguas, usa el pie Ideas clave."""
    try:
        with open(ruta, "r", encoding="utf-8-sig") as archivo:
            primera_linea = archivo.readline()
            if primera_linea.strip() == "---":
                lineas_metadatos = []
                for linea in archivo:
                    if linea.strip() in {"---", "..."}:
                        break
                    lineas_metadatos.append(linea)
                try:
                    metadatos = yaml.safe_load("".join(lineas_metadatos)) or {}
                except yaml.YAMLError:
                    metadatos = {}

                palabras = _como_lista(metadatos.get("keywords", [])) if isinstance(metadatos, dict) else []
                if palabras:
                    return palabras
                cuerpo = archivo.read()
            else:
                cuerpo = primera_linea + archivo.read()
    except (OSError, UnicodeError):
        return []

    return _extraer_ideas_clave(cuerpo)


def buscar_notas(termino_busqueda):
    """Busca por nombre de archivo o por palabra clave en notas Markdown."""
    termino = termino_busqueda.strip()
    if not termino or not os.path.isdir(RUTA_BOVEDA):
        return []
    termino_normalizado = _normalizar(termino)
    resultados = []

    for carpeta_actual, subcarpetas, archivos in os.walk(RUTA_BOVEDA):
        subcarpetas[:] = [
            carpeta for carpeta in subcarpetas
            if carpeta.casefold() not in CARPETAS_OMITIDAS
        ]
        for archivo in archivos:
            if not archivo.casefold().endswith(".md"):
                continue

            ruta = os.path.join(carpeta_actual, archivo)
            coincide_nombre = termino_normalizado in _normalizar(os.path.splitext(archivo)[0])
            palabras_clave = _leer_palabras_clave(ruta)
            coincidencias_clave = [
                palabra for palabra in palabras_clave
                if termino_normalizado in _normalizar(palabra)
            ]
            if coincide_nombre or coincidencias_clave:
                resultados.append({
                    "ruta": ruta,
                    "nombre": archivo,
                    "coincide_nombre": coincide_nombre,
                    "palabras_clave": coincidencias_clave,
                })

    resultados.sort(key=lambda resultado: (
        not any(_normalizar(palabra) == termino_normalizado for palabra in resultado["palabras_clave"]),
        not bool(resultado["palabras_clave"]),
        _normalizar(resultado["nombre"]),
    ))
    return resultados


def buscar_notas_por_nombre(termino_busqueda):
    """Compatibilidad con ventanas de Polymatux abiertas antes de este cambio."""
    return [resultado["ruta"] for resultado in buscar_notas(termino_busqueda)]


def leer_contenido_nota(ruta_nota):
    with open(ruta_nota, "r", encoding="utf-8") as archivo:
        return archivo.read()


if __name__ == "__main__":
    termino = input("¿Qué nombre o palabra clave buscas?: ").strip()
    encontrados = buscar_notas(termino)

    if not encontrados:
        print("No encontré notas con ese nombre o palabra clave.")
    else:
        print(f"Encontré {len(encontrados)} nota(s):\n")
        for numero, nota in enumerate(encontrados[:10], 1):
            detalle = []
            if nota["palabras_clave"]:
                detalle.append("palabra clave: " + ", ".join(nota["palabras_clave"]))
            if nota["coincide_nombre"]:
                detalle.append("coincide en el nombre")
            print(f"{numero}. {nota['nombre']} — {'; '.join(detalle)}")
        if len(encontrados) > 10:
            print(f"\n… y {len(encontrados) - 10} más.")
