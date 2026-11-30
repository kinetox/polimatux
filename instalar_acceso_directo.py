"""Crea accesos directos locales de Polymatux en Inicio y, opcionalmente, Escritorio."""

import argparse
import os
import sys
from pathlib import Path


def localizar_escritorio():
    candidatos = (
        Path.home() / "Desktop",
        Path.home() / "Escritorio",
        Path(os.environ.get("USERPROFILE", "")) / "Desktop",
    )
    return next((ruta for ruta in candidatos if ruta.is_dir()), None)


def crear_acceso(shell, destino, pythonw, script, raiz, icono):
    destino.parent.mkdir(parents=True, exist_ok=True)
    acceso = shell.CreateShortCut(str(destino))
    acceso.TargetPath = str(pythonw)
    acceso.Arguments = f'"{script}"'
    acceso.WorkingDirectory = str(raiz)
    acceso.Description = "Polymatux — Sócrates de Silicio"
    acceso.IconLocation = f"{icono},0"
    acceso.Save()


def crear_accesos_directos(escritorio=False):
    if sys.platform != "win32":
        raise RuntimeError("Los accesos directos de Polymatux solo se crean en Windows.")

    raiz = Path(__file__).resolve().parent
    pythonw = raiz / "venv" / "Scripts" / "pythonw.exe"
    script = raiz / "interfaz_polymatux.py"
    icono = raiz / "polymatux.ico"
    if not pythonw.is_file():
        raise FileNotFoundError(f"No se encontró el Python del entorno virtual: {pythonw}")
    if not script.is_file() or not icono.is_file():
        raise FileNotFoundError("Falta la interfaz o el icono de Polymatux en la carpeta del proyecto.")

    appdata = os.environ.get("APPDATA")
    if not appdata:
        raise EnvironmentError("Windows no informó la carpeta AppData del usuario.")
    menu_inicio = Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs"

    import win32com.client

    shell = win32com.client.Dispatch("WScript.Shell")
    creados = []
    acceso_inicio = menu_inicio / "Polymatux.lnk"
    crear_acceso(shell, acceso_inicio, pythonw, script, raiz, icono)
    creados.append(acceso_inicio)

    if escritorio:
        carpeta_escritorio = localizar_escritorio()
        if carpeta_escritorio is None:
            raise FileNotFoundError("No se encontró la carpeta del escritorio.")
        acceso_escritorio = carpeta_escritorio / "Polymatux.lnk"
        crear_acceso(shell, acceso_escritorio, pythonw, script, raiz, icono)
        creados.append(acceso_escritorio)

    return creados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--desktop",
        action="store_true",
        help="Crea también un acceso directo en el escritorio.",
    )
    args = parser.parse_args()

    for ruta in crear_accesos_directos(escritorio=args.desktop):
        print(f"Acceso directo creado: {ruta}")


if __name__ == "__main__":
    main()
