import subprocess
import os

RUTA_PIPER = os.path.join("piper", "piper", "piper.exe")
RUTA_VOZ = os.path.join("piper", "piper", "voces", "es_MX-claude-high.onnx")

def hablar(texto, archivo_salida="respuesta_voz.wav"):
    comando = [RUTA_PIPER, "--model", RUTA_VOZ, "--output_file", archivo_salida]

    proceso = subprocess.run(
        comando,
        input=texto.encode("utf-8"),
        capture_output=True
    )

    if proceso.returncode == 0:
        print(f"Audio generado: {archivo_salida}")
        # Reproducir automáticamente el audio
        os.startfile(archivo_salida)
    else:
        print("Error generando audio:", proceso.stderr.decode("utf-8", errors="ignore"))

# Prueba directa
if __name__ == "__main__":
    texto_prueba = input("¿Qué quieres que diga Polymatux?: ")
    hablar(texto_prueba)