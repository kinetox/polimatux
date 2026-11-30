"""Herramientas compartidas para crear notas de conocimiento en Obsidian."""

import os
import random
import re
import string
from datetime import date

import yaml


CAMPOS_NOTA = (
    "TITULO",
    "TESIS_INTERPRETATIVA",
    "SINTESIS",
    "RECORRIDO",
    "CONCEPTOS",
    "RESONANCIAS",
    "TENSIONES",
    "PREGUNTAS",
    "IDEAS_CLAVE",
    "ENTIDADES",
    "TEXTO_DESTILADO",
)


INSTRUCCIONES_FILOSOFICAS = """Escribe en español con una voz ensayística, clara, cálida y profundamente curiosa: la de un lector que acompaña a pensar. La inteligencia debe sentirse en la precisión y en la belleza de las conexiones, nunca en una voz mecánica que anuncia que está analizando.

No entregues un resumen escolar ni una transcripción apenas corregida. Reconstruye el movimiento del pensamiento: qué pregunta lo impulsa, qué afirmación defiende, cómo avanza y dónde encuentra sus límites. Ilumina las ideas sin fingir certezas.

No añadas una sección de aplicaciones prácticas. No uses frases de plantilla como «el contenido aborda», «en conclusión», «como modelo de IA» o «posibles aplicaciones». No inventes datos, citas, intenciones ni relaciones con autores. Cuando el tema lo permita, enlaza explícitamente la reflexión con al menos un pensador o una obra de la tradición; nombra la persona u obra y explica con precisión qué ilumina esa cercanía y dónde se separan las ideas. Preséntalo como lectura interpretativa, nunca como influencia demostrada. No fuerces nombres cuando no exista una resonancia sólida.

Devuelve únicamente los campos indicados, cada etiqueta en una línea propia y en el orden pedido. En RECORRIDO, CONCEPTOS, RESONANCIAS, TENSIONES y PREGUNTAS usa viñetas de Markdown; cada viñeta debe contener una idea desarrollada, no una palabra suelta. En IDEAS_CLAVE y ENTIDADES separa los elementos con comas. Ajusta TEXTO_DESTILADO al origen: 800–1200 palabras para YouTube; 500–900 para artículos si la fuente los permite; para texto libre respeta la escala del original. No alargues textos breves con contenido inventado. En todos los casos elimina reiteraciones y conserva los argumentos, matices y ejemplos imprescindibles."""


def parsear_campos(respuesta):
    """Separa la respuesta del modelo por etiquetas y conserva sus párrafos."""
    campos = {campo: [] for campo in CAMPOS_NOTA}
    campo_actual = None
    etiquetas = set(CAMPOS_NOTA)

    for linea in respuesta.splitlines():
        coincidencia = re.match(r"^\s*([A-Z_]+)\s*:\s*(.*)$", linea)
        if coincidencia and coincidencia.group(1) in etiquetas:
            campo_actual = coincidencia.group(1)
            valor = coincidencia.group(2).strip()
            if valor:
                campos[campo_actual].append(valor)
        elif campo_actual:
            campos[campo_actual].append(linea.rstrip())

    return {
        campo: "\n".join(lineas).strip()
        for campo, lineas in campos.items()
    }


def _limpiar_marcado_exterior(valor):
    """Quita negrita/cursiva que no debe formar parte del nombre de un metadato."""
    valor = valor.strip()
    cambio = True
    while cambio:
        cambio = False
        for marcador in ("**", "__", "*", "_"):
            if valor.startswith(marcador) and valor.endswith(marcador) and len(valor) > 2 * len(marcador):
                valor = valor[len(marcador):-len(marcador)].strip()
                cambio = True
                break
    return valor


def lista_de_valores(valor):
    """Convierte listas separadas por coma o viñetas en valores limpios."""
    if not valor or valor.strip().lower() in {"ninguna", "ninguno", "no aplica"}:
        return []

    lineas = [linea.strip() for linea in valor.splitlines() if linea.strip()]
    if len(lineas) > 1 or (lineas and re.match(r"^[-*•]\s+", lineas[0])):
        elementos = [re.sub(r"^[-*•]\s+", "", linea).strip() for linea in lineas]
    else:
        elementos = re.split(r"[,;]", valor)

    return [
        _limpiar_marcado_exterior(elemento.strip().strip('"\''))
        for elemento in elementos if elemento.strip()
    ]


def limitar_palabras(texto, maximo):
    """Recorta el texto excedente en un límite de oración cuando sea posible."""
    coincidencias = list(re.finditer(r"\S+", texto))
    if len(coincidencias) <= maximo:
        return texto.strip()

    corte = coincidencias[maximo - 2].end()
    prefijo = texto[:corte]
    cierres = list(re.finditer(r"[.!?…][\"'»”)]*(?=\s|$)", prefijo))
    if cierres:
        ultimo_cierre = cierres[-1].end()
        if ultimo_cierre >= corte * 0.82:
            prefijo = prefijo[:ultimo_cierre]

    return prefijo.rstrip(" \n\t,;:") + " […]"


def _texto_con_viñetas(valor):
    if not valor:
        return "_Sin desarrollar en la fuente._"
    lineas = [linea.strip() for linea in valor.splitlines() if linea.strip()]
    if len(lineas) == 1 and lineas[0].strip(" -*•").lower() in {
        "ninguna", "ninguno", "no aplica"
    }:
        return "_No hay una resonancia claramente sustentada por la fuente._"
    if not lineas:
        return "_Sin desarrollar en la fuente._"
    return "\n".join(
        linea if re.match(r"^[-*•]\s+", linea) else f"- {linea}"
        for linea in lineas
    )


def _cita_bloque(valor):
    lineas = [linea.strip() for linea in valor.splitlines() if linea.strip()]
    if not lineas:
        return "> _No se pudo formular una tesis interpretativa._"
    return "\n".join(f"> {linea}" for linea in lineas)


def _nombres_conceptos(valor, respaldo):
    """Extrae los nombres breves de los conceptos para el frontmatter."""
    nombres = []
    for linea in valor.splitlines():
        linea = re.sub(r"^\s*[-*•]\s+", "", linea).strip()
        if linea:
            nombre = re.split(r"\s*[—–:]\s+", linea, maxsplit=1)[0].strip()
            nombres.append(_limpiar_marcado_exterior(nombre))
    return nombres or respaldo


def _conceptos_con_vinculos(valor):
    """Convierte los conceptos desarrollados en enlaces internos de Obsidian."""
    lineas = [linea.strip() for linea in valor.splitlines() if linea.strip()]
    resultado = []
    for linea in lineas:
        linea = re.sub(r"^[-*•]\s+", "", linea).strip()
        partes = re.split(r"\s*[—–:]\s+", linea, maxsplit=1)
        nombre = _limpiar_marcado_exterior(partes[0].strip())
        desarrollo = partes[1].strip() if len(partes) > 1 else ""
        if nombre and not nombre.startswith("[["):
            nombre = f"[[{nombre}]]"
        resultado.append(f"- {nombre}" + (f" — {desarrollo}" if desarrollo else ""))
    return "\n".join(resultado) or "_Sin desarrollar en la fuente._"


def _enlaces(valores):
    if not valores:
        return "_Ninguna identificada._"
    enlaces = []
    for valor in valores:
        valor = _limpiar_marcado_exterior(valor)
        enlaces.append(valor if valor.startswith("[[") else f"[[{valor}]]")
    return ", ".join(enlaces)


def renderizar_nota(respuesta, fuente, tipo, carpeta_destino, max_palabras):
    """Crea una nota filosóficamente estructurada, con metadatos YAML y nombre único."""
    campos = parsear_campos(respuesta)
    titulo = campos["TITULO"].splitlines()[0].strip().strip('"')
    texto_destilado = campos["TEXTO_DESTILADO"]
    if not titulo or not texto_destilado:
        faltantes = [
            campo for campo, valor in (("TITULO", titulo), ("TEXTO_DESTILADO", texto_destilado))
            if not valor
        ]
        raise ValueError("La respuesta de DeepSeek no contiene: " + ", ".join(faltantes))

    ideas = lista_de_valores(campos["IDEAS_CLAVE"])
    entidades = lista_de_valores(campos["ENTIDADES"])
    conceptos = _nombres_conceptos(campos["CONCEPTOS"], ideas)
    tags = ["polymatux", tipo] + [
        re.sub(r"[^\w-]+", "-", idea.lower(), flags=re.UNICODE).strip("-")
        for idea in ideas
    ]
    metadatos = {
        "title": titulo,
        "source_type": tipo,
        "source_url": fuente or None,
        "created": date.today().isoformat(),
        "tags": list(dict.fromkeys(tag for tag in tags if tag)),
        "keywords": ideas,
        "concepts": conceptos or ideas,
        "entities": entidades,
    }
    frontmatter = yaml.safe_dump(
        metadatos, allow_unicode=True, sort_keys=False, default_flow_style=False
    ).strip()

    texto_destilado = limitar_palabras(texto_destilado, max_palabras)
    etiqueta_texto = {
        "youtube": "Transcripción destilada",
        "texto": "Desarrollo del texto",
        "articulo": "Desarrollo del artículo",
    }.get(tipo, "Desarrollo de la fuente")
    referencia = fuente if fuente else "_No aplica; texto proporcionado directamente en Polymatux._"
    contenido = f"""---
{frontmatter}
---

# {titulo}

> [!abstract] Tesis interpretativa
{_cita_bloque(campos['TESIS_INTERPRETATIVA'])}

## Síntesis

{campos['SINTESIS'] or '_La fuente no ofreció una síntesis diferenciada._'}

## Recorrido del pensamiento

{_texto_con_viñetas(campos['RECORRIDO'])}

## Conceptos en juego

{_conceptos_con_vinculos(campos['CONCEPTOS'])}

## Resonancias filosóficas

{_texto_con_viñetas(campos['RESONANCIAS'])}

## Tensiones que permanecen

{_texto_con_viñetas(campos['TENSIONES'])}

## Preguntas para seguir pensando

{_texto_con_viñetas(campos['PREGUNTAS'])}

## {etiqueta_texto}

{texto_destilado}

---

**URL:** {referencia}
**Ideas clave:** {_enlaces(ideas)}
**Entidades:** {_enlaces(entidades)}
"""

    nombre_limpio = re.sub(r'[<>:"/\\|?*]', "", titulo).strip(" .")[:90]
    if not nombre_limpio:
        nombre_limpio = "Nota Polymatux"
    sufijo = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    ruta = os.path.join(carpeta_destino, f"{nombre_limpio}-{sufijo}.md")
    os.makedirs(carpeta_destino, exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(contenido)
    return ruta
