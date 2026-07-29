import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

DURACION_SEGUNDOS = 5
FRECUENCIA_MUESTREO = 16000
ARCHIVO_TEMPORAL = "grabacion_temporal.wav"

print("Cargando modelo de reconocimiento de voz (esto puede tardar un momento la primera vez)...")
modelo = WhisperModel("medium", device="cpu", compute_type="int8")

def grabar_audio(duracion=DURACION_SEGUNDOS):
    print(f"\nGrabando durante {duracion} segundos... ¡Habla ahora!")
    audio = sd.rec(int(duracion * FRECUENCIA_MUESTREO), samplerate=FRECUENCIA_MUESTREO, channels=1, dtype="int16")
    sd.wait()
    write(ARCHIVO_TEMPORAL, FRECUENCIA_MUESTREO, audio)
    print("Grabación terminada.")

def transcribir(archivo=ARCHIVO_TEMPORAL):
    segmentos, info = modelo.transcribe(archivo, language="es")
    texto_completo = " ".join([segmento.text for segmento in segmentos])
    return texto_completo.strip()

if __name__ == "__main__":
    grabar_audio()
    print("Transcribiendo...")
    resultado = transcribir()
    print(f"\nEscuché: \"{resultado}\"")