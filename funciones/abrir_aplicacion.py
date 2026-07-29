import subprocess
import re
import os

# Diccionario: nombre amigable -> comando real
# Se buscan primero en rutas comunes de Windows
RUTAS_COMUNES = [
    os.environ.get("LOCALAPPDATA", ""),
    os.environ.get("APPDATA", ""),
    os.environ.get("PROGRAMFILES", "C:\\Program Files"),
    os.environ.get("PROGRAMFILES(X86)", "C:\\Program Files (x86)"),
    os.path.join(os.environ.get("USERPROFILE", ""), "AppData", "Local"),
    os.path.join(os.environ.get("USERPROFILE", ""), "AppData", "Roaming"),
    "C:\\Program Files",
    "C:\\Program Files (x86)",
    "C:\\Windows",
    "C:\\Windows\\System32",
]


def buscar_ejecutable(nombre_exe):
    """Busca un ejecutable en rutas comunes de Windows"""
    for ruta in RUTAS_COMUNES:
        for root, dirs, files in os.walk(ruta):
            for f in files:
                if f.lower() == nombre_exe.lower():
                    return os.path.join(root, f)
            # No profundizar demasiado
            if root.count(os.sep) > 5:
                break
    return None


aplicaciones_conocidas = {
    # Sistema
    "calculadora": "calc.exe",
    "bloc de notas": "notepad.exe",
    "notepad": "notepad.exe",
    "explorador": "explorer.exe",
    "explorador de archivos": "explorer.exe",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "simbolo del sistema": "cmd.exe",
    "powershell": "powershell.exe",
    "terminal": "wt.exe",
    "administrador de tareas": "taskmgr.exe",
    "panel de control": "control.exe",
    "configuracion": "ms-settings:",
    "bluetooth": "ms-settings:bluetooth",
    "wifi": "ms-settings:network-wifi",
    "camara": "microsoft.windows.camera:",
    "grabadora de voz": "voice recorder:",
    "reloj": "ms-clock:",
    "mapas": "bingmaps:",
    "notas rapidas": "ms-sticky notes:",
    "tienda": "ms-windows-store:",
    "fotos": "ms-photos:",
    "musica": "ms-windows-mediaplayer:",
    "reproductor multimedia": "wmplayer.exe",
    "capturas": "snippingtool.exe",
    "recortes": "snippingtool.exe",
    "volumen": "sndvol.exe",
    "teclado en pantalla": "osk.exe",
    "narrador": "narrator.exe",
    "lupa": "magnify.exe",

    # Navegadores
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "mozilla": "firefox.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "navegador": "msedge.exe",
    "brave": "brave.exe",
    "opera": "opera.exe",
    "vivaldi": "vivaldi.exe",

    # Office
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "powerpoint": "POWERPNT.EXE",
    "outlook": "OUTLOOK.EXE",
    "onenote": "ONENOTE.EXE",
    "access": "MSACCESS.EXE",
    "publisher": "MSPUB.EXE",
    "teams": "Teams.exe",
    "microsoft teams": "Teams.exe",

    # Comunicación
    "telegram": "Telegram.exe",
    "whatsapp": "WhatsApp.exe",
    "discord": "Discord.exe",
    "slack": "slack.exe",
    "zoom": "Zoom.exe",
    "skype": "Skype.exe",
    "signal": "signal.exe",

    # Multimedia
    "spotify": "Spotify.exe",
    "vlc": "vlc.exe",
    "reproductor vlc": "vlc.exe",
    "itunes": "iTunes.exe",
    "netflix": "ms-windows-store://netflix",

    # Utilidades
    "7-zip": "7zFM.exe",
    "winrar": "WinRAR.exe",
    "notepad++": "notepad++.exe",
    "sublime text": "sublime_text.exe",
    "visual studio code": "Code.exe",
    "vscode": "Code.exe",
    "code": "Code.exe",
    "git bash": "git-bash.exe",
    "postman": "Postman.exe",
    "docker": "Docker Desktop.exe",
    "obsidian": "Obsidian.exe",
    "notion": "Notion.exe",
    "evernote": "Evernote.exe",
    "trello": "Trello.exe",
}


def limpiar_nombre(texto):
    """Limpia el texto de puntuación, espacios y caracteres no deseados"""
    texto = texto.lower().strip()
    # Quitar puntuación común que el dictado por voz puede agregar
    texto = texto.strip(".,;:!¡¿?\"'")
    # Quitar espacios múltiples
    texto = re.sub(r'\s+', ' ', texto)
    return texto.strip()


def abrir_aplicacion(nombre):
    nombre_original = nombre
    nombre = limpiar_nombre(nombre)

    # Detectar texto residual del dictado por voz
    if "grabando" in nombre or ("habla" in nombre and "texto" in nombre):
        return "Error: parece que el dictado por voz no se completo. Intenta escribir el nombre directamente."

    # 1. Buscar en el diccionario
    comando = aplicaciones_conocidas.get(nombre)

    if comando:
        try:
            # Si es una URI de Windows (ms-settings:, ms-windows-store:, etc.)
            if comando.startswith("ms-"):
                subprocess.Popen(["cmd", "/c", "start", "", comando], shell=False)
                print(f"Abriendo {nombre}...")
                return
            # Si es un ejecutable simple, buscar su ruta completa
            if not comando.startswith("C:\\") and not comando.startswith("\\\\"):
                ruta_completa = buscar_ejecutable(comando)
                if ruta_completa:
                    subprocess.Popen([ruta_completa], shell=False)
                    print(f"Abriendo {nombre}...")
                    return
                # Si no se encuentra, intentar con 'start' (puede fallar)
                subprocess.Popen(["cmd", "/c", "start", "", comando], shell=False)
                print(f"Abriendo {nombre}...")
                return
            else:
                subprocess.Popen([comando], shell=False)
                print(f"Abriendo {nombre}...")
                return
        except Exception as e:
            print(f"Error al abrir {nombre}: {e}")

    # 2. Intentar buscar el ejecutable en rutas comunes
    exe_buscado = f"{nombre}.exe"
    ruta_encontrada = buscar_ejecutable(exe_buscado)
    if ruta_encontrada:
        try:
            subprocess.Popen([ruta_encontrada], shell=False)
            print(f"Abriendo {nombre}...")
            return
        except Exception as e:
            print(f"Error al abrir {nombre}: {e}")

    # 3. Intentar con 'start' como último recurso (puede mostrar error de Windows)
    try:
        subprocess.Popen(["cmd", "/c", "start", "", nombre], shell=False)
        print(f"Intentando abrir '{nombre}'...")
    except Exception as e:
        apps_list = list(aplicaciones_conocidas.keys())
        print(f"No conozco la aplicacion '{nombre_original}'.")
        print(f"Aplicaciones disponibles ({len(apps_list)}): {', '.join(sorted(apps_list))}")
        print(f"Error: {e}")


# Prueba directa
if __name__ == "__main__":
    nombre = input("Que aplicacion quieres abrir?: ")
    abrir_aplicacion(nombre)
