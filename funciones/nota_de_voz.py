import os
import re
import time
import yaml
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from openai import OpenAI
from datetime import datetime
from functools import lru_cache

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

clave_api = config["apis"]["deepseek_key"]
cliente = OpenAI(api_key=clave_api, base_url="https://api.deepseek.com")
CARPETA_DESTINO = os.path.join(config["rutas"]["boveda_obsidian"],"Oráculo Polymatux", "Rizomas Repentinos")

FRECUENCIA_MUESTREO = 16000
ARCHIVO_TEMPORAL = "nota_voz_temporal.wav"
UMBRAL_SILENCIO = 300
SEGUNDOS_SILENCIO_PARA_PARAR = 4.0
DURACION_MAXIMA = 120


@lru_cache(maxsize=1)
def obtener_modelo():
    """Carga Whisper solo cuando se necesita (una sola vez)"""
    from faster_whisper import WhisperModel
    print("Cargando modelo de voz...")
    return WhisperModel("medium", device="cpu", compute_type="int8")


def grabar_con_deteccion_silencio():
    print("\nGrabando tu nota... (piensa con calma, esperaré tus pausas)")
    bloques_audio = []
    segundos_en_silencio = 0
    ha_hablado = False
    tiempo_inicio = time.time()
    tamano_bloque = int(FRECUENCIA_MUESTREO * 0.1)

    with sd.InputStream(samplerate=FRECUENCIA_MUESTREO, channels=1, dtype="int16") as stream:
        while True:
            bloque, _ = stream.read(tamano_bloque)
            bloques_audio.append(bloque)
            volumen = np.abs(bloque).mean()

            if volumen > UMBRAL_SILENCIO:
                ha_hablado = True
                segundos_en_silencio = 0
            elif ha_hablado:
                segundos_en_silencio += 0.1

            if ha_hablado and segundos_en_silencio >= SEGUNDOS_SILENCIO_PARA_PARAR:
                break
            if time.time() - tiempo_inicio > DURACION_MAXIMA:
                break

    audio_completo = np.concatenate(bloques_audio, axis=0)
    write(ARCHIVO_TEMPORAL, FRECUENCIA_MUESTREO, audio_completo)


def transcribir():
    modelo = obtener_modelo()
    segmentos, _ = modelo.transcribe(ARCHIVO_TEMPORAL, language="es")
    return " ".join([s.text for s in segmentos]).strip()


def estructurar_con_deepseek(texto_dictado):
    respuesta = cliente.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": """Recibirás una idea o reflexión dictada por voz.
Estructúrala con EXACTAMENTE este formato, sin texto adicional:

TITULO: (título breve y descriptivo de la idea)
DESTILACION: (la idea desarrollada y bien redactada, preservando la intención original)
PALABRAS_CLAVE: (entre 3 y 5 palabras de un solo término cada una, separadas por comas)
ENTIDADES: (nombres propios, autores u obras mencionadas. Si no hay, escribe "Ninguna")"""},
            {"role": "user", "content": texto_dictado}
        ]
    )
    return respuesta.choices[0].message.content


def guardar_nota(contenido_procesado):
    lineas = contenido_procesado.split("\n")
    titulo, destilacion, palabras_clave, entidades = "", "", "", ""
    seccion_actual = None

    for linea in lineas:
        if linea.startswith("TITULO:"):
            titulo = linea.replace("TITULO:", "").strip()
        elif linea.startswith("DESTILACION:"):
            seccion_actual = "destilacion"
            destilacion = linea.replace("DESTILACION:", "").strip()
        elif linea.startswith("PALABRAS_CLAVE:"):
            seccion_actual = "palabras"
            palabras_clave = linea.replace("PALABRAS_CLAVE:", "").strip()
        elif linea.startswith("ENTIDADES:"):
            seccion_actual = "entidades"
            entidades = linea.replace("ENTIDADES:", "").strip()
        elif seccion_actual == "destilacion":
            destilacion += " " + linea.strip()

    nombre_archivo_limpio = re.sub(r'[<>:"/\\|?*]', '', titulo)[:60]
    palabras_enlazadas = ", ".join([f"[[{p.strip()}]]" for p in palabras_clave.split(",") if p.strip()])

    if entidades.strip().lower() == "ninguna":
        entidades_enlazadas = "Ninguna"
    else:
        entidades_enlazadas = ", ".join([f"[[{item.strip()}]]" for item in entidades.split(",") if item.strip()])

    import random, string
    id_unico = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    nombre_archivo = f"{nombre_archivo_limpio}-{id_unico}.md"

    os.makedirs(CARPETA_DESTINO, exist_ok=True)
    ruta_completa = os.path.join(CARPETA_DESTINO, nombre_archivo)

    fecha_actual = datetime.now().strftime("%Y-%m-%d")
    hora_actual = datetime.now().strftime("%H:%M")

    contenido_md = f"""# {titulo}

## Destilación

{destilacion}

---

**Palabras clave:** {palabras_enlazadas}
**Entidades:** {entidades_enlazadas}
**Fecha:** {fecha_actual}
**Hora:** {hora_actual}
"""

    with open(ruta_completa, "w", encoding="utf-8") as archivo:
        archivo.write(contenido_md)

    return ruta_completa


if __name__ == "__main__":
    input("Presiona Enter cuando estés listo para dictar tu nota...")
    grabar_con_deteccion_silencio()
    print("Transcribiendo...")
    texto = transcribir()
    print(f"Dijiste: \"{texto}\"")

    print("Estructurando con DeepSeek...")
    resultado = estructurar_con_deepseek(texto)
    ruta = guardar_nota(resultado)
    print(f"\n¡Listo! Nota guardada en: {ruta}")
