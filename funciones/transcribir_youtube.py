import re

import yaml
from youtube_transcript_api import YouTubeTranscriptApi
from llm_cliente import crear_cliente_deepseek
from formato_nota import INSTRUCCIONES_FILOSOFICAS, renderizar_nota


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
    return " ".join(segmento.text for segmento in lista_transcripcion)


def procesar_con_deepseek(transcripcion_cruda):
    cliente, modelo = crear_cliente_deepseek()
    instrucciones = f"""{INSTRUCCIONES_FILOSOFICAS}

ORIGEN: transcripción oral de un video. Reconoce la voz y el recorrido propio del expositor; distingue sus afirmaciones de tus resonancias interpretativas. La transcripción destilada debe quedar entre 800 y 1200 palabras.

Devuelve exactamente estos campos, en este orden:
TITULO: título fiel a la fuente, claro y sugerente
TESIS_INTERPRETATIVA: una formulación breve que revele el núcleo de sentido, sin atribuir al expositor más de lo que dice
SINTESIS: síntesis de 3 a 5 líneas
RECORRIDO: 3 a 6 viñetas que reconstruyan cómo avanza el pensamiento
CONCEPTOS: 4 a 7 viñetas; explica qué significa cada concepto en este video
RESONANCIAS: 1 a 4 viñetas de diálogo pertinente con pensadores u obras, o «Ninguna» si no hay una conexión sólida
TENSIONES: 2 a 4 viñetas con ambigüedades, paradojas o preguntas que la fuente deja abiertas
PREGUNTAS: 3 a 5 preguntas genuinas que inviten a continuar la reflexión, sin convertirlas en tareas
IDEAS_CLAVE: 3 a 6 términos breves separados por comas
ENTIDADES: personas y obras relevantes, separadas por comas; «Ninguna» si no hay
TEXTO_DESTILADO: relato en prosa de 800 a 1200 palabras. Elimina repeticiones, muletillas y transiciones vacías. Conserva la secuencia de los argumentos, los matices y los ejemplos decisivos. No inventes citas textuales."""

    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": instrucciones},
            {"role": "user", "content": transcripcion_cruda},
        ],
    )
    return respuesta.choices[0].message.content


def guardar_nota(contenido_procesado, url_original):
    return renderizar_nota(
        respuesta=contenido_procesado,
        fuente=url_original,
        tipo="youtube",
        carpeta_destino=CARPETA_DESTINO,
        max_palabras=1200,
    )


if __name__ == "__main__":
    url = input("Pega la URL del video de YouTube: ").strip()
    id_video = extraer_id_video(url)

    if not id_video:
        print("No pude identificar el video en esa URL.")
    else:
        print("Extrayendo transcripción...")
        transcripcion_cruda = obtener_transcripcion_cruda(id_video)
        print("Procesando con DeepSeek...")
        resultado = procesar_con_deepseek(transcripcion_cruda)
        ruta_guardada = guardar_nota(resultado, url)
        print(f"\n¡Listo! Nota guardada en: {ruta_guardada}")
