"""
Crea un acceso directo de Polymatux en el escritorio con el icono personalizado.
Ejecuta este script UNA SOLA VEZ para instalar el acceso directo.
"""
import os
import sys
from pathlib import Path

def crear_acceso_directo():
    # Ruta del escritorio
    escritorio = Path.home() / "Desktop"
    if not escritorio.exists():
        escritorio = Path.home() / "Escritorio"
    if not escritorio.exists():
        escritorio = Path(os.environ.get("USERPROFILE", "")) / "Desktop"
    if not escritorio.exists():
        print("No se pudo encontrar la carpeta del escritorio.")
        return False

    ruta_proyecto = Path(__file__).parent.resolve()
    ruta_pythonw = ruta_proyecto / "venv" / "Scripts" / "pythonw.exe"
    ruta_script = ruta_proyecto / "interfaz_polymatux.py"
    ruta_icono = ruta_proyecto / "polymatux.ico"
    ruta_acceso = escritorio / "Polymatux.lnk"

    # Crear acceso directo usando Windows Script Host
    import win32com.client
    shell = win32com.client.Dispatch("WScript.Shell")
    acceso = shell.CreateShortCut(str(ruta_acceso))

    acceso.TargetPath = str(ruta_pythonw)
    acceso.Arguments = f'"{ruta_script}"'
    acceso.WorkingDirectory = str(ruta_proyecto)
    acceso.Description = "Polymatux — Sócrates de Silicio"
    acceso.IconLocation = str(ruta_icono)

    acceso.Save()

    print(f"✅ Acceso directo creado en: {ruta_acceso}")
    print(f"   Ejecutable: {ruta_pythonw}")
    print(f"   Icono: {ruta_icono}")
    return True

if __name__ == "__main__":
    try:
        import win32com.client
        crear_acceso_directo()
    except ImportError:
        print("Instalando dependencia necesaria (pywin32)...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "pywin32"], check=True)
        print("Dependencia instalada. Ejecuta este script de nuevo.")
