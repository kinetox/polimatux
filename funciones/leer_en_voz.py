import pyperclip
import subprocess
import os

RUTA_PIPER = os.path.join("piper", "piper", "piper.exe")
RUTA_VOZ = os.path.join("piper", "piper", "voces", "es_MX-claude-high.onnx")

def hablar(texto, archivo_salida="lectura_voz.wav"):
    comando = [RUTA_PIPER, "--model", RUTA_VOZ, "--output_file", archivo_salida]
    proceso = subprocess.run(comando, input=texto.encode("utf-8"), capture_output=True)
    if proceso.returncode == 0:
        os.startfile(archivo_salida)
    else:
        print("Error generando audio:", proceso.stderr.decode("utf-8", errors="ignore"))

def leer_portapapeles():
    texto = pyperclip.paste()
    if not texto.strip():
        print("No hay texto en el portapapeles.")
        return
    print(f"Leyendo: \"{texto[:80]}...\"" if len(texto) > 80 else f"Leyendo: \"{texto}\"")
    hablar(texto)

if __name__ == "__main__":
    input("Copia el texto que quieres que Polymatux lea, y presiona Enter aquí...")
    leer_portapapeles()