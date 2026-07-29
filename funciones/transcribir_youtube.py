import os
import re
import yaml
from youtube_transcript_api import YouTubeTranscriptApi
from llm_cliente import crear_cliente_deepseek

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

CARPETA_DESTINO = config["rutas"]["carpeta_transcripciones"]

def extraer_id_video(url):
    patrones = [r"v=([a-zA-Z0-9_-]{11})", r"youtu\.be/([a-zA-Z0-9_-]{11})"]
    for patron in patrones:
        coincidencia = re.search(patron, url)
        if coincidencia:
            return coincidencia.group(1)
    return None

def obtener_transcripcion_cruda(id_video):
    api = YouTubeTranscriptApi()
    lista_transcripcion = api.fetch(id_video, languages=["es", "en"])
    texto_completo = " ".join([segmento.text for segmento in lista_transcripcion])
    return texto_completo

def procesar_con_deepseek(transcripcion_cruda):
    cliente, modelo = crear_cliente_deepseek()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": """Recibirás la transcripción cruda de un video de YouTube (posiblemente en inglés u otro idioma).
TRADÚCELA COMPLETAMENTE AL ESPAÑOL y luego genera el análisis en español.

Genera una respuesta con EXACTAMENTE este formato, sin texto adicional, TODO EN ESPAÑOL:

TITULO: (un título descriptivo en español según la temática real del video)
SINTESIS: (3 a 5 líneas en español resumiendo lo esencial)
IDEAS_CLAVE: (entre 3 y 5 palabras clave en español de un solo término cada una, separadas por comas, sin incluir nombres propios ni títulos de obras)
ENTIDADES: (nombres propios relevantes mencionados: autores, científicos, personas, Y obras como libros/películas/pinturas si se mencionan. Separados por comas. Si no hay ninguno, escribe "Ninguna")
TRANSCRIPCION_PULIDA: (una versión condensada y pulida de la transcripción TRADUCIDA AL ESPAÑOL, entre 800 y 1200 palabras. Elimina muletillas y relleno conversacional. Si el video es largo, PRIORIZA los argumentos centrales y datos clave sobre el detalle conversacional, condensando de forma inteligente para respetar ese límite de extensión, sin perder el sentido ni los puntos principales)"""},
            {"role": "user", "content": transcripcion_cruda}
        ]
    )
    return respuesta.choices[0].message.content

def guardar_nota(contenido_procesado, url_original):
    lineas = contenido_procesado.split("\n")
    titulo, sintesis, ideas_clave, entidades, transcripcion_pulida = "", "", "", "", ""
    seccion_actual = None

    for linea in lineas:
        if linea.startswith("TITULO:"):
            titulo = linea.replace("TITULO:", "").strip()
        elif linea.startswith("SINTESIS:"):
            seccion_actual = "sintesis"
            sintesis = linea.replace("SINTESIS:", "").strip()
        elif linea.startswith("IDEAS_CLAVE:"):
            seccion_actual = "ideas"
            ideas_clave = linea.replace("IDEAS_CLAVE:", "").strip()
        elif linea.startswith("ENTIDADES:"):
            seccion_actual = "entidades"
            entidades = linea.replace("ENTIDADES:", "").strip()
        elif linea.startswith("TRANSCRIPCION_PULIDA:"):
            seccion_actual = "transcripcion"
            transcripcion_pulida = linea.replace("TRANSCRIPCION_PULIDA:", "").strip()
        elif seccion_actual == "sintesis":
            sintesis += " " + linea.strip()
        elif seccion_actual == "transcripcion":
            transcripcion_pulida += " " + linea.strip()

    nombre_archivo_limpio = re.sub(r'[<>:"/\\|?*]', '', titulo)[:60]

    ideas_clave_enlazadas = ", ".join([f"[[{palabra.strip()}]]" for palabra in ideas_clave.split(",") if palabra.strip()])

    if entidades.strip().lower() == "ninguna":
        entidades_enlazadas = "Ninguna"
    else:
        entidades_enlazadas = ", ".join([f"[[{item.strip()}]]" for item in entidades.split(",") if item.strip()])

    import random, string
    id_unico = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    nombre_archivo = f"{nombre_archivo_limpio}-{id_unico}.md"

    os.makedirs(CARPETA_DESTINO, exist_ok=True)
    ruta_completa = os.path.join(CARPETA_DESTINO, nombre_archivo)

    contenido_md = f"""# {titulo}

## Síntesis rápida

{sintesis}

## Transcripción

{transcripcion_pulida}

---

**URL:** {url_original}
**Ideas clave:** {ideas_clave_enlazadas}
**Entidades:** {entidades_enlazadas}
"""

    with open(ruta_completa, "w", encoding="utf-8") as archivo:
        archivo.write(contenido_md)

    return ruta_completa

if __name__ == "__main__":
    url = input("Pega la URL del video de YouTube: ").strip()
    id_video = extraer_id_video(url)

    if not id_video:
        print("No pude identificar el video en esa URL.")
    else:
        print("Extrayendo transcripción...")
        transcripcion_cruda = obtener_transcripcion_cruda(id_video)
        print("Procesando con DeepSeek (esto puede tardar un momento)...")
        resultado = procesar_con_deepseek(transcripcion_cruda)
        ruta_guardada = guardar_nota(resultado, url)
        print(f"\n¡Listo! Nota guardada en: {ruta_guardada}")