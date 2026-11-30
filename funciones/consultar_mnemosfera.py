"""Búsqueda literal y semántica de notas Markdown de Obsidian."""

from __future__ import annotations

import hashlib
import html
import os
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote

import yaml


with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    CONFIG = yaml.safe_load(archivo) or {}

RUTA_BOVEDA = Path(CONFIG.get("rutas", {}).get("boveda_obsidian", ""))
CARPETAS_OMITIDAS = {".obsidian", ".trash", ".git", "node_modules"}
CLAVES_BUSCABLES = ("keywords", "tags", "concepts", "entities", "palabras_clave", "conceptos", "entidades")
PATRON_FRONTMATTER = re.compile(r"\A\ufeff?---\s*\r?\n(.*?)\r?\n(?:---|\.\.\.)\s*\r?\n(.*)\Z", re.DOTALL)
PATRON_MARKDOWN = re.compile(r"!\[([^\]]*)\]\([^)]*\)|\[([^\]]+)\]\([^)]*\)|\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
MODELO_SEMANTICO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def _normalizar(texto: str) -> str:
    separado = unicodedata.normalize("NFKD", str(texto).casefold())
    return "".join(caracter for caracter in separado if not unicodedata.combining(caracter))


def _a_lista(valor):
    if isinstance(valor, str):
        return [parte.strip().strip("#") for parte in re.split(r"[,;]", valor) if parte.strip()]
    if isinstance(valor, dict):
        return [str(clave).strip() for clave in valor if str(clave).strip()]
    if isinstance(valor, (list, tuple, set)):
        salida = []
        for elemento in valor:
            salida.extend(_a_lista(elemento) if isinstance(elemento, (list, tuple, set)) else [str(elemento).strip().strip("#")])
        return [elemento for elemento in salida if elemento]
    return []


def _leer_nota(ruta: Path) -> dict:
    try:
        texto = ruta.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return {"metadatos": {}, "cuerpo": "", "texto": ""}

    coincidencia = PATRON_FRONTMATTER.match(texto)
    metadatos = {}
    cuerpo = texto
    if coincidencia:
        try:
            metadatos = yaml.safe_load(coincidencia.group(1)) or {}
        except yaml.YAMLError:
            metadatos = {}
        if not isinstance(metadatos, dict):
            metadatos = {}
        cuerpo = coincidencia.group(2)

    campos = []
    for clave in CLAVES_BUSCABLES:
        campos.extend(_a_lista(metadatos.get(clave, [])))
    # También lee las palabras clave del pie usado por las notas anteriores.
    for linea in cuerpo.splitlines():
        if re.match(r"^\s*\*\*(?:ideas clave|palabras clave):\*\*", linea, re.IGNORECASE):
            contenido = re.sub(r"^\s*\*\*(?:ideas clave|palabras clave):\*\*\s*", "", linea, flags=re.IGNORECASE)
            enlaces = re.findall(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", contenido)
            campos.extend(enlaces or re.split(r"[,;]", contenido))

    cuerpo_plano = PATRON_MARKDOWN.sub(lambda m: next((grupo for grupo in m.groups() if grupo), ""), cuerpo)
    cuerpo_plano = re.sub(r"[`*_>#]", " ", cuerpo_plano)
    cuerpo_plano = re.sub(r"\s+", " ", cuerpo_plano).strip()
    return {
        "metadatos": metadatos,
        "cuerpo": cuerpo,
        "texto": cuerpo_plano,
        "campos": list(dict.fromkeys(campo.strip().strip("*_` ") for campo in campos if campo and campo.strip())),
    }


def _recorrer_notas():
    if not RUTA_BOVEDA.is_dir():
        return
    for carpeta_actual, subcarpetas, archivos in os.walk(RUTA_BOVEDA):
        subcarpetas[:] = [
            carpeta for carpeta in subcarpetas
            if carpeta.casefold() not in CARPETAS_OMITIDAS and not carpeta.startswith(".")
        ]
        for nombre in archivos:
            if nombre.casefold().endswith(".md"):
                ruta = Path(carpeta_actual) / nombre
                try:
                    ruta_relativa = ruta.relative_to(RUTA_BOVEDA).as_posix()
                except ValueError:
                    continue
                yield ruta, ruta_relativa


def _fragmento(texto: str, termino: str, extension: int = 110) -> str:
    if not texto:
        return "Sin texto legible en la nota."
    normalizado = _normalizar(texto)
    consulta = _normalizar(termino)
    posicion = normalizado.find(consulta) if consulta else -1
    if posicion < 0:
        return texto[: min(len(texto), 240)] + ("…" if len(texto) > 240 else "")
    inicio = max(0, posicion - extension)
    fin = min(len(texto), posicion + len(termino) + extension)
    return ("…" if inicio else "") + texto[inicio:fin].strip() + ("…" if fin < len(texto) else "")


def buscar_literal(termino_busqueda: str, limite: int = 40) -> list[dict]:
    """Busca títulos, metadatos y texto completo de las notas Markdown."""
    termino = str(termino_busqueda or "").strip()
    if not termino or not RUTA_BOVEDA.is_dir():
        return []
    q = _normalizar(termino)
    resultados = []
    for ruta, relativa in _recorrer_notas():
        nota = _leer_nota(ruta)
        nombre = ruta.stem
        nombre_norm = _normalizar(nombre)
        campos = nota.get("campos", [])
        campos_hit = [campo for campo in campos if q in _normalizar(campo)]
        texto_norm = _normalizar(nota.get("texto", ""))
        ocurrencias = texto_norm.count(q) if q else 0
        titulo_hit = q in nombre_norm
        if not (titulo_hit or campos_hit or ocurrencias):
            continue
        puntuacion = (100 if nombre_norm == q else 60 if titulo_hit else 0)
        puntuacion += 35 if any(_normalizar(campo) == q for campo in campos_hit) else min(25, 10 * len(campos_hit))
        puntuacion += min(15, ocurrencias * 2)
        resultados.append({
            "ruta": str(ruta), "ruta_relativa": relativa, "nombre": nombre,
            "palabras_clave": campos_hit, "fragmento": _fragmento(nota.get("texto", ""), termino),
            "puntuacion": puntuacion, "tipo": "literal",
        })
    resultados.sort(key=lambda nota: (-nota["puntuacion"], _normalizar(nota["nombre"])))
    return resultados[:limite]


def _ruta_indice() -> Path:
    raiz = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return raiz / "Polymatux" / "indice_mnemosfera"


def _trocear(texto: str, max_caracteres: int = 1500) -> list[tuple[str, str]]:
    """Crea fragmentos breves conservando el encabezado que les da contexto."""
    fragmentos = []
    encabezado = ""
    actual = ""

    def guardar():
        nonlocal actual
        if actual.strip():
            fragmentos.append((encabezado, actual.strip()))
        actual = ""

    for linea in texto.splitlines():
        if linea.lstrip().startswith("#"):
            guardar()
            encabezado = linea.lstrip("# ").strip()[:180]
            continue
        linea = linea.strip()
        if not linea:
            guardar()
            continue
        if len(actual) + len(linea) + 1 <= max_caracteres:
            actual = f"{actual}\n{linea}" if actual else linea
        else:
            guardar()
            while len(linea) > max_caracteres:
                fragmentos.append((encabezado, linea[:max_caracteres]))
                linea = linea[max_caracteres:]
            actual = linea
    guardar()
    return fragmentos or [("", texto[:max_caracteres])]


def _modelo_embeddings():
    try:
        from fastembed import TextEmbedding
    except ImportError as error:
        raise RuntimeError("Falta FastEmbed. Ejecuta de nuevo instalar_polymatux.py para instalar las dependencias de búsqueda.") from error
    return TextEmbedding(model_name=MODELO_SEMANTICO, cache_dir=str(_ruta_indice() / "modelos"))


def _abrir_db():
    try:
        import lancedb
    except ImportError as error:
        raise RuntimeError("Falta LanceDB. Ejecuta de nuevo instalar_polymatux.py para instalar las dependencias de búsqueda.") from error
    carpeta = _ruta_indice() / "vectores"
    carpeta.mkdir(parents=True, exist_ok=True)
    return lancedb.connect(str(carpeta))


def indexar_mnemosfera() -> dict:
    """Indexa todas las notas localmente; conserva vectores de notas sin cambios."""
    if not RUTA_BOVEDA.is_dir():
        return {"tipo": "texto", "texto": f"No encuentro la bóveda configurada: {RUTA_BOVEDA}"}

    db = _abrir_db()
    existentes = {}
    if "fragmentos" in db.table_names():
        tabla = db.open_table("fragmentos")
        for fila in tabla.to_arrow().to_pylist():
            existentes[(fila["ruta_relativa"], fila["huella"], fila["numero"])] = fila

    notas = []
    reutilizados = 0
    nuevos = []
    for ruta, relativa in _recorrer_notas():
        try:
            contenido = ruta.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            continue
        huella = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
        fragmentos = _trocear(contenido)
        nota = _leer_nota(ruta)
        titulo = nota.get("metadatos", {}).get("title", ruta.stem)
        if not isinstance(titulo, str):
            titulo = ruta.stem
        for numero, (encabezado, texto) in enumerate(fragmentos):
            fila = existentes.get((relativa, huella, numero))
            if fila and fila.get("modelo") == MODELO_SEMANTICO:
                vector = fila["vector"]
                reutilizados += 1
            else:
                nuevos.append((relativa, huella, numero, titulo, encabezado, texto))
                continue
            notas.append({"id": f"{relativa}::{numero}", "ruta_relativa": relativa, "huella": huella,
                          "numero": numero, "titulo": titulo, "encabezado": encabezado, "texto": texto,
                          "modelo": MODELO_SEMANTICO, "vector": vector})

    if nuevos:
        modelo = _modelo_embeddings()
        vectores = modelo.embed([fila[5] for fila in nuevos])
        for datos, vector in zip(nuevos, vectores):
            relativa, huella, numero, titulo, encabezado, texto = datos
            notas.append({"id": f"{relativa}::{numero}", "ruta_relativa": relativa, "huella": huella,
                          "numero": numero, "titulo": titulo, "encabezado": encabezado, "texto": texto,
                          "modelo": MODELO_SEMANTICO, "vector": vector.tolist()})

    if notas:
        db.create_table("fragmentos", data=notas, mode="overwrite")
    elif "fragmentos" in db.table_names():
        db.drop_table("fragmentos")
    return {
        "tipo": "texto",
        "texto": f"Índice de Mnemosfera actualizado. {len({fila['ruta_relativa'] for fila in notas})} notas, "
                 f"{len(notas)} fragmentos. Se reutilizaron {reutilizados} fragmentos sin cambios y "
                 f"se calcularon {len(nuevos)} nuevos. El índice y el modelo quedan en este equipo, fuera de Google Drive.",
    }


def _buscar_semantico(termino: str, limite: int = 50) -> list[dict]:
    db = _abrir_db()
    if "fragmentos" not in db.table_names():
        return []
    modelo = _modelo_embeddings()
    vector = next(modelo.embed([termino]))
    filas = db.open_table("fragmentos").search(vector.tolist()).limit(limite).to_list()
    resultados = []
    vistos = set()
    for fila in filas:
        relativa = fila["ruta_relativa"]
        if relativa in vistos:
            continue
        vistos.add(relativa)
        resultados.append({
            "ruta": str(RUTA_BOVEDA / Path(relativa)), "ruta_relativa": relativa, "nombre": Path(relativa).stem,
            "palabras_clave": [], "fragmento": fila["texto"][:300], "encabezado": fila["encabezado"],
            "puntuacion": float(fila.get("_distance", 0)), "tipo": "semántico",
        })
    return resultados


def buscar_mnemosfera(termino_busqueda: str, modo: str = "combinada") -> dict:
    """Busca literal, semánticamente o con combinación de ambas señales."""
    termino = str(termino_busqueda or "").strip()
    if not termino:
        return {"tipo": "html", "html": "Escribe un nombre, una palabra clave o una idea para buscar."}

    literal = buscar_literal(termino)
    semantico = []
    error_semantico = None
    if modo in {"combinada", "semantica"}:
        try:
            semantico = _buscar_semantico(termino)
        except Exception as error:
            error_semantico = str(error)

    if modo == "literal":
        resultados = literal
        nota_modo = "Coincidencias en títulos, metadatos y contenido."
    elif modo == "semantica":
        resultados = semantico
        nota_modo = "Resultados por semejanza de significado."
    else:
        nota_modo = "Combina coincidencias explícitas con cercanía de significado."
        posiciones = {}
        for grupo in (literal, semantico):
            for posicion, nota in enumerate(grupo, 1):
                clave = nota["ruta_relativa"].casefold()
                if clave not in posiciones:
                    posiciones[clave] = dict(nota, _fusion=0, _tipos=set())
                posiciones[clave]["_fusion"] += 1 / (60 + posicion)
                posiciones[clave]["_tipos"].add(nota["tipo"])
                if nota["tipo"] == "semántico":
                    posiciones[clave]["fragmento"] = nota["fragmento"]
                    posiciones[clave]["encabezado"] = nota.get("encabezado", "")
        resultados = sorted(posiciones.values(), key=lambda nota: -nota["_fusion"])

    piezas = [f"<p><b>{html.escape(str(len(resultados)))}</b> resultado(s) para <b>{html.escape(termino)}</b>. {html.escape(nota_modo)}</p>"]
    if error_semantico:
        piezas.append(f"<p style='color:#9a633e'>La parte semántica no está disponible: {html.escape(error_semantico)}. "
                      "Puedes usar la búsqueda literal o pulsar <b>Actualizar índice</b>.</p>")
    elif modo in {"combinada", "semantica"} and not semantico:
        piezas.append("<p style='color:#72808a'>El índice semántico aún no existe. Usa <b>Actualizar índice</b> en esta ventana; la búsqueda literal ya está disponible.</p>")
    if not resultados:
        piezas.append("<p>No encontré notas. Prueba con otro término o una idea expresada con otras palabras.</p>")

    for numero, nota in enumerate(resultados[:30], 1):
        ruta = Path(nota["ruta"])
        enlace = "open-note:" + quote(ruta.as_posix(), safe="/:")
        titulo = html.escape(nota["nombre"])
        ruta_texto = html.escape(nota["ruta_relativa"])
        piezas.append(f"<p><b>{numero}.</b> <a href='{html.escape(enlace, quote=True)}'>{titulo}</a> "
                      f"<span style='color:#72808a'>· {ruta_texto}</span><br>")
        if nota.get("palabras_clave"):
            piezas.append("<span style='color:#397f79'>Metadatos: " + html.escape(", ".join(nota["palabras_clave"])) + "</span><br>")
        if nota.get("encabezado"):
            piezas.append("<span style='color:#72808a'>" + html.escape(nota["encabezado"]) + "</span><br>")
        piezas.append(html.escape(nota.get("fragmento", "")) + "</p>")
    if len(resultados) > 30:
        piezas.append(f"<p>Se muestran 30 de {len(resultados)} resultados.</p>")
    return {"tipo": "html", "html": "\n".join(piezas)}


def buscar_notas(termino_busqueda):
    """Compatibilidad para las llamadas de búsqueda anteriores."""
    return buscar_literal(termino_busqueda)


def buscar_notas_por_nombre(termino_busqueda):
    return [resultado["ruta"] for resultado in buscar_literal(termino_busqueda)]


def leer_contenido_nota(ruta_nota):
    return Path(ruta_nota).read_text(encoding="utf-8")
