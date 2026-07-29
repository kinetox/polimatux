"""
Dictado rápido para el botón 🎤 Voz de la interfaz.
Graba, transcribe con Whisper y devuelve el texto.
Versión para usar desde un hilo (sin terminal separada).
"""
import sys
import os
import time
import tempfile
import json
import traceback
import numpy as np

ARCHIVO_RESULTADO = os.path.join(tempfile.gettempdir(), "polymatux_dictado_resultado.json")
ARCHIVO_ERROR = os.path.join(tempfile.gettempdir(), "polymatux_dictado_error.json")


def dictado_rapido(progreso_callback=None):
    """
    Graba audio y transcribe con Whisper.
    
    Args:
        progreso_callback: función opcional que recibe strings de progreso
    
    Returns:
        str con el texto transcrito, o None si falló
    """
    def reportar(msg):
        if progreso_callback:
            progreso_callback(msg)
        try:
            print(msg)
            if sys.stdout:
                sys.stdout.flush()
        except:
            pass  # Ignorar errores de stdout (None en algunas GUIs)
    
    try:
        reportar("⏳ Cargando modelo de voz...")
        
        from faster_whisper import WhisperModel
        modelo = WhisperModel("medium", device="cpu", compute_type="int8")
        
        reportar("✅ Modelo listo. 🟢 GRABANDO... Habla y espera.")
        
        import sounddevice as sd
        
        FRECUENCIA_MUESTREO = 16000
        UMBRAL_SILENCIO = 0.02
        SEGUNDOS_SILENCIO = 1.5
        DURACION_MAXIMA = 30
        
        bloques_audio = []
        segundos_en_silencio = 0
        ha_hablado = False
        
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
                tiempo_inicio = time.time()
                while True:
                    time.sleep(0.1)
                    if ha_hablado and segundos_en_silencio > SEGUNDOS_SILENCIO:
                        reportar("🔇 Silencio detectado. Transcribiendo...")
                        break
                    if time.time() - tiempo_inicio > DURACION_MAXIMA:
                        reportar("⏰ Tiempo máximo alcanzado (30s).")
                        break
        except KeyboardInterrupt:
            reportar("⛔ Grabación cancelada.")
            return None
        
        if not bloques_audio:
            reportar("⚠️ No se detectó voz.")
            time.sleep(1)
            return None
        
        audio_completo = np.concatenate(bloques_audio, axis=0).flatten()
        
        reportar("🔄 Transcribiendo...")
        segments, _ = modelo.transcribe(audio_completo, language="es", beam_size=5)
        texto = " ".join(seg.text for seg in segments)
        
        if not texto.strip():
            reportar("⚠️ No se pudo transcribir el audio.")
            time.sleep(1)
            return None
        
        reportar(f'✅ Dictado: "{texto}"')
        
        # Guardar resultado en archivo temporal (por si acaso)
        with open(ARCHIVO_RESULTADO, "w", encoding="utf-8") as f:
            json.dump({"texto": texto, "timestamp": time.time()}, f)
        
        time.sleep(0.5)
        return texto
        
    except Exception as e:
        error_msg = f"Error: {e}"
        reportar(f"❌ {error_msg}")
        # Guardar el error
        with open(ARCHIVO_ERROR, "w", encoding="utf-8") as f:
            json.dump({"error": error_msg, "timestamp": time.time()}, f)
        time.sleep(2)
        return None


if __name__ == "__main__":
    # Envolver TODO en try/except para capturar cualquier error
    error_guardado = None
    try:
        # Asegurar directorio de trabajo correcto
        script_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(script_dir)
        os.chdir(parent_dir)
        if parent_dir not in sys.path:
            sys.path.insert(0, parent_dir)
        
        resultado = dictado_rapido()
        if resultado:
            print(f"\n✅ Texto transcrito: {resultado}")
        else:
            print("\n⚠️ No se obtuvo texto.")
    except Exception as e:
        error_msg = f"Error en dictado_rapido: {e}\n{traceback.format_exc()}"
        error_guardado = error_msg
        try:
            print(f"❌ {error_msg}")
        except:
            pass
        # Guardar el error
        try:
            with open(ARCHIVO_ERROR, "w", encoding="utf-8") as f:
                json.dump({"error": error_msg, "timestamp": time.time()}, f)
        except:
            pass
    
    # Pausa con sleep (más confiable que input cuando stdin es None)
    try:
        print("\nLa ventana se cerrará en 10 segundos...")
        time.sleep(10)
    except:
        time.sleep(10)
