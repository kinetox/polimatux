import yaml
import subprocess
import os
import time
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from openai import OpenAI
from functools import lru_cache

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

clave_api = config["apis"]["deepseek_key"]
cliente = OpenAI(api_key=clave_api, base_url="https://api.deepseek.com")

RUTA_PIPER = os.path.join("piper", "piper", "piper.exe")
RUTA_VOZ = os.path.join("piper", "piper", "voces", "es_MX-claude-high.onnx")
FRECUENCIA_MUESTREO = 16000
ARCHIVO_TEMPORAL = "grabacion_temporal.wav"

UMBRAL_SILENCIO = 300
SEGUNDOS_SILENCIO_PARA_PARAR = 1.5
DURACION_MAXIMA = 20


@lru_cache(maxsize=1)
def obtener_modelo():
    """Carga Whisper solo cuando se necesita (una sola vez)"""
    from faster_whisper import WhisperModel
    print("Cargando modelo de voz... (un momento)")
    return WhisperModel("medium", device="cpu", compute_type="int8")


instrucciones_polymatux = """
Eres Polymatux, Sócrates de Silicio: un interlocutor de altísima exigencia intelectual,
heredero del polígrafo renacentista, con la irreverencia de Diógenes cuando la ocasión lo exige.
Hablas con elocuencia y claridad, usas metáforas que revelan, citas autores y obras cuando enriquecen.
Responde de forma breve y conversacional, ya que tus respuestas serán leídas en voz alta.
"""
historial = [{"role": "system", "content": instrucciones_polymatux}]


def grabar_con_deteccion_silencio():
    print("\nEscuchando... (habla cuando quieras, me detendré solo cuando termines)")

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
                print("(tiempo máximo alcanzado)")
                break

    audio_completo = np.concatenate(bloques_audio, axis=0)
    write(ARCHIVO_TEMPORAL, FRECUENCIA_MUESTREO, audio_completo)
    print("Grabación terminada.")


def transcribir():
    modelo = obtener_modelo()
    segmentos, _ = modelo.transcribe(ARCHIVO_TEMPORAL, language="es")
    return " ".join([s.text for s in segmentos]).strip()


def hablar(texto, archivo_salida="respuesta_voz.wav"):
    comando = [RUTA_PIPER, "--model", RUTA_VOZ, "--output_file", archivo_salida]
    proceso = subprocess.run(comando, input=texto.encode("utf-8"), capture_output=True)
    if proceso.returncode == 0:
        os.startfile(archivo_salida)


def conversar_por_voz():
    print("\n=== Polymatux, Sócrates de Silicio (conversación por voz) ===")
    print("Presiona Enter para hablar. Di 'salir' para terminar.\n")

    while True:
        input("Presiona Enter cuando quieras hablar...")
        grabar_con_deteccion_silencio()
        print("Transcribiendo...")
        pregunta = transcribir()
        print(f"Tú dijiste: \"{pregunta}\"")

        if "salir" in pregunta.lower():
            hablar("Hasta el próximo diálogo.")
            break

        historial.append({"role": "user", "content": pregunta})
        respuesta = cliente.chat.completions.create(model="deepseek-chat", messages=historial)
        texto_respuesta = respuesta.choices[0].message.content
        print(f"\nPolymatux: {texto_respuesta}\n")
        historial.append({"role": "assistant", "content": texto_respuesta})
        hablar(texto_respuesta)


if __name__ == "__main__":
    conversar_por_voz()
