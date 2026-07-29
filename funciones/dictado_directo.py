"""
Dictado directo de Polymatux
Graba por micrófono, transcribe con Whisper y escribe donde está el cursor
"""
import time
import numpy as np
import sounddevice as sd
import pyperclip
from pynput.keyboard import Key, Controller
from functools import lru_cache
import os
import tempfile

FRECUENCIA_MUESTREO = 16000
UMBRAL_SILENCIO = 0.02       # Para float32 (rango -1 a 1)
SEGUNDOS_SILENCIO_PARA_PARAR = 1.5
DURACION_MAXIMA = 30

teclado = Controller()


@lru_cache(maxsize=1)
def obtener_modelo():
    """Carga Whisper solo cuando se necesita (una sola vez)"""
    from faster_whisper import WhisperModel
    print("Cargando modelo de reconocimiento de voz (primera vez toma unos segundos)...")
    return WhisperModel("base", device="cpu", compute_type="int8")


def grabar_con_deteccion_silencio():
    print("\n🎤 Grabando... (habla, me detendré solo cuando termines)")
    bloques_audio = []
    segundos_en_silencio = 0
    ha_hablado = False
    tiempo_inicio = time.time()
    tamano_bloque = int(FRECUENCIA_MUESTREO * 0.1)

    def callback(indata, frames, time_info, status):
        nonlocal segundos_en_silencio, ha_hablado
        volumen = np.max(np.abs(indata))
        if volumen > UMBRAL_SILENCIO:
            ha_hablado = True
            segundos_en_silencio = 0
        elif ha_hablado:
            segundos_en_silencio += frames / FRECUENCIA_MUESTREO
        if ha_hablado:
            bloques_audio.append(indata.copy())

    try:
        with sd.InputStream(samplerate=FRECUENCIA_MUESTREO, channels=1, callback=callback, dtype=np.float32):
            while True:
                time.sleep(0.1)
                if ha_hablado and segundos_en_silencio >= SEGUNDOS_SILENCIO_PARA_PARAR:
                    print("\nSilencio detectado. Finalizando...")
                    break
                if time.time() - tiempo_inicio > DURACION_MAXIMA:
                    print("\nTiempo máximo alcanzado.")
                    break
    except KeyboardInterrupt:
        print("\nGrabación cancelada.")
        return None

    if not bloques_audio:
        print("No se detectó voz.")
        return None

    audio_completo = np.concatenate(bloques_audio, axis=0).flatten()
    return audio_completo


def transcribir(audio):
    modelo = obtener_modelo()
    print("Transcribiendo...")
    # beam_size=1 (greedy) es más rápido, suficiente para dictado
    segmentos, _ = modelo.transcribe(audio, language="es", beam_size=1)
    texto = " ".join([s.text for s in segmentos]).strip()
    return texto


def escribir_donde_este_el_cursor(texto):
    pyperclip.copy(texto)
    time.sleep(0.3)
    teclado.press(Key.ctrl)
    teclado.press('v')
    teclado.release('v')
    teclado.release(Key.ctrl)


def dictar():
    print("=== Dictado directo de Polymatux ===")
    print("Posiciona el cursor donde quieras que aparezca el texto.")
    print("La grabación empezará en 1.5 segundos...\n")
    time.sleep(1.5)

    audio = grabar_con_deteccion_silencio()
    if audio is None:
        print("No se pudo grabar audio.")
        return

    texto = transcribir(audio)
    if not texto:
        print("No se pudo transcribir el audio.")
        return

    print(f"\nTexto: \"{texto}\"")
    print("Escribiendo en el cursor...")
    escribir_donde_este_el_cursor(texto)
    print("✅ Listo!")


if __name__ == "__main__":
    dictar()
    input("\nPresiona Enter para cerrar...")
