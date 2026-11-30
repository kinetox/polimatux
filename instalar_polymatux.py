#!/usr/bin/env python3
"""
Instalador de Polymatux — Sócrates de Silicio
===============================================
Permite seleccionar la bóveda local de Obsidian, configura el entorno virtual
y deja todo listo para usar.

Uso:
    python instalar_polymatux.py

Requisitos:
    - Python 3.10 o superior instalado
    - Google Drive Desktop instalado si la bóveda se sincroniza con Drive
"""

import os
import sys
import argparse
import shutil
import subprocess
import json
import getpass

# ─── Colores para la terminal ────────────────────────────────────────────────

VERDE = "\033[92m"
AMARILLO = "\033[93m"
AZUL = "\033[94m"
ROJO = "\033[91m"
RESET = "\033[0m"
NEGRITA = "\033[1m"


def info(msg):
    print(f"{AZUL}[INFO]{RESET} {msg}")


def ok(msg):
    print(f"{VERDE}[OK]{RESET} {msg}")


def adv(msg):
    print(f"{AMARILLO}[!]{RESET} {msg}")


def error(msg):
    print(f"{ROJO}[ERROR]{RESET} {msg}")


# ─── Utilidades ───────────────────────────────────────────────────────────────

def preguntar_si_no(pregunta, por_defecto="s"):
    """Pregunta sí/no al usuario y retorna True/False."""
    opciones = {"s": True, "n": False}
    defecto_str = "S/n" if por_defecto == "s" else "s/N"
    while True:
        resp = input(f"{pregunta} [{defecto_str}]: ").strip().lower()
        if not resp:
            return opciones[por_defecto]
        if resp in opciones:
            return opciones[resp]
        print("Responde 's' o 'n'.")


# ─── Paso 1: Entorno virtual ─────────────────────────────────────────────────

def crear_entorno_virtual():
    """Crea o actualiza el entorno virtual e instala las dependencias."""
    ruta_venv = os.path.join(os.getcwd(), "venv")
    if not os.path.exists(ruta_venv):
        info("Creando entorno virtual...")
        resultado = subprocess.run(
            [sys.executable, "-m", "venv", "venv"],
            capture_output=True, text=True
        )
        if resultado.returncode != 0:
            error(f"No se pudo crear el entorno virtual:\n{resultado.stderr}")
            return False
        ok("Entorno virtual creado.")
    else:
        ok("El entorno virtual ya existe; se actualizarán las dependencias del proyecto.")

    # Determinar el Python del venv
    if sys.platform == "win32":
        python_venv = os.path.join(ruta_venv, "Scripts", "python.exe")
    else:
        python_venv = os.path.join(ruta_venv, "bin", "python")

    info("Instalando o actualizando dependencias desde requirements.txt...")
    resultado = subprocess.run(
        [python_venv, "-m", "pip", "install", "-r", "requirements.txt"],
        capture_output=True, text=True
    )
    if resultado.returncode != 0:
        error(f"Error instalando dependencias:\n{resultado.stderr}")
        return False
    ok("Dependencias instaladas correctamente.")
    return True


def seleccionar_carpeta(mensaje):
    """
    Abre un selector de carpeta con Tkinter.
    Si no está disponible, pide la ruta por terminal.
    """
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        carpeta = filedialog.askdirectory(title=mensaje)
        root.destroy()
        return carpeta if carpeta else None
    except Exception:
        adv("No se pudo abrir el selector gráfico.")
        ruta = input(f"{mensaje}\nEscribe la ruta manualmente: ").strip()
        return ruta if ruta else None


def validar_boveda_obsidian(boveda):
    """Normaliza y valida una ruta de bóveda que contenga la carpeta .obsidian."""
    if not boveda:
        return None
    boveda = os.path.abspath(os.path.expanduser(boveda.strip().strip('"')))
    if os.path.isdir(os.path.join(boveda, ".obsidian")):
        return boveda
    return None


def seleccionar_boveda_obsidian():
    """Pide seleccionar la bóveda y valida que contenga la configuración de Obsidian."""
    while True:
        boveda = seleccionar_carpeta(
            "Selecciona la carpeta raíz de tu bóveda de Obsidian (la que contiene .obsidian)"
        )
        if not boveda:
            return None
        boveda_validada = validar_boveda_obsidian(boveda)
        if boveda_validada:
            ok(f"Bóveda de Obsidian seleccionada: {boveda_validada}")
            return boveda_validada
        adv("Esa carpeta no contiene .obsidian. Selecciona la carpeta raíz de la bóveda.")


def preparar_carpetas_destino(boveda):
    """Muestra y, si se acepta, crea las carpetas de artículos y transcripciones."""
    carpetas = [
        os.path.join(boveda, "Oráculo Polymatux", "Transcripciones-YouTube"),
        os.path.join(boveda, "Oráculo Polymatux", "Articulos-Web"),
    ]
    faltantes = [ruta for ruta in carpetas if not os.path.isdir(ruta)]

    info("Notas de YouTube → " + carpetas[0])
    info("Notas de artículos → " + carpetas[1])

    if faltantes and preguntar_si_no("¿Crear las carpetas de destino que faltan?", por_defecto="s"):
        for carpeta in faltantes:
            os.makedirs(carpeta, exist_ok=True)
            ok(f"Carpeta preparada: {carpeta}")


def leer_clave_api_existente(ruta_config):
    """Recupera sin mostrar la clave local para conservarla al cambiar la bóveda."""
    if not os.path.isfile(ruta_config):
        return None

    with open(ruta_config, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            if linea.lstrip().startswith("deepseek_key:"):
                valor = linea.split(":", 1)[1].strip()
                try:
                    if valor.startswith('"'):
                        valor = json.loads(valor)
                    elif valor.startswith("'") and valor.endswith("'"):
                        valor = valor[1:-1]
                except (json.JSONDecodeError, TypeError):
                    return None
                return valor if valor and valor != "TU_CLAVE_AQUI" else None
    return None


# ─── Paso 3: Configurar config.yaml ──────────────────────────────────────────

def generar_config(boveda):
    """
    Genera el archivo config/config.yaml con las rutas detectadas.
    Retorna True si se generó correctamente.
    """
    ruta_config = os.path.join(os.getcwd(), "config", "config.yaml")
    ruta_ejemplo = os.path.join(os.getcwd(), "config", "config.yaml.example")

    # Si ya existe, preguntar si sobrescribir
    if os.path.exists(ruta_config):
        if not preguntar_si_no("¿Ya existe config/config.yaml. ¿Sobrescribirlo?"):
            adv("No se actualizó la configuración; la bóveda seleccionada no quedaría aplicada.")
            return False

    # Rutas derivadas de la bóveda
    carpeta_transcripciones = os.path.join(boveda, "Oráculo Polymatux", "Transcripciones-YouTube")
    carpeta_articulos = os.path.join(boveda, "Oráculo Polymatux", "Articulos-Web")

    # Leer el ejemplo como plantilla
    if os.path.exists(ruta_ejemplo):
        with open(ruta_ejemplo, "r", encoding="utf-8") as f:
            plantilla = f.read()
    else:
        plantilla = """# Configuración de Polymatux
# Generado automáticamente por el instalador

rutas:
  boveda_obsidian: "RUTA_A_TU_BOVEDA"
  carpeta_transcripciones: "RUTA_A_TRANSCRIPCIONES"
  carpeta_articulos: "RUTA_A_ARTICULOS"

apis:
  deepseek_key: "TU_CLAVE_AQUI"
"""

    # Conservar la clave local cuando ya existe; nunca mostrarla ni escribirla en Git.
    clave_existente = leer_clave_api_existente(ruta_config)
    print()
    if clave_existente and not preguntar_si_no(
        "¿Quieres cambiar la API key de DeepSeek que ya está guardada?", por_defecto="n"
    ):
        api_key = clave_existente
    else:
        adv("Necesitas una API key de DeepSeek para usar las funciones de IA.")
        api_key = getpass.getpass(
            "Pega tu API key (no se mostrará; Enter para configurarla después): "
        ).strip()

    # Reemplazar marcadores por rutas JSON válidas también para YAML,
    # con escape correcto de las barras invertidas de Windows.
    config_contenido = plantilla.replace(
        '"RUTA_A_TU_BOVEDA"', json.dumps(boveda)
    ).replace(
        '"RUTA_A_TRANSCRIPCIONES"', json.dumps(carpeta_transcripciones)
    ).replace(
        '"RUTA_A_ARTICULOS"', json.dumps(carpeta_articulos)
    ).replace(
        '"TU_CLAVE_AQUI"', json.dumps(api_key or "TU_CLAVE_AQUI")
    )

    # Escribir archivo
    os.makedirs(os.path.dirname(ruta_config), exist_ok=True)
    with open(ruta_config, "w", encoding="utf-8") as f:
        f.write(config_contenido)

    ok(f"config.yaml generado en: {ruta_config}")
    if not api_key:
        adv("⚠️  Recuerda editar config/config.yaml y poner tu API key de DeepSeek.")
    return True


# ─── Instalar acceso directo ──────────────────────────────────────────────────

def instalar_acceso_directo():
    """Crea un acceso en Inicio y ofrece otro opcional en el escritorio."""
    ruta_script = os.path.join(os.getcwd(), "instalar_acceso_directo.py")
    if not os.path.exists(ruta_script):
        adv("No se encontró 'instalar_acceso_directo.py'. Se omite.")
        return False

    python_venv = os.path.join(os.getcwd(), "venv", "Scripts", "python.exe")
    if not os.path.isfile(python_venv):
        adv("No se encontró el Python del entorno virtual para crear los accesos directos.")
        return False

    argumentos = [python_venv, ruta_script]
    crear_escritorio = preguntar_si_no(
        "¿Quieres crear también un acceso directo en el escritorio?"
    )
    if crear_escritorio:
        argumentos.append("--desktop")

    info("Creando acceso directo en el menú Inicio...")
    resultado = subprocess.run(argumentos, capture_output=True, text=True)
    if resultado.returncode == 0:
        for linea in resultado.stdout.splitlines():
            ok(linea)
        return True

    adv(f"No se pudo crear el acceso directo:\n{resultado.stderr or resultado.stdout}")
    return False


# ─── Verificar rutas ─────────────────────────────────────────────────────────

def verificar_rutas(boveda):
    """Verifica que las rutas importantes existan."""
    print()
    info("Verificando rutas...")

    if boveda and os.path.isdir(os.path.join(boveda, ".obsidian")):
        ok(f"✓ Bóveda Obsidian: {boveda}")
    else:
        adv(f"✗ No se encontró una bóveda de Obsidian válida: {boveda}")

    for nombre, relativa in (
        ("Transcripciones de YouTube", os.path.join("Oráculo Polymatux", "Transcripciones-YouTube")),
        ("Artículos web", os.path.join("Oráculo Polymatux", "Articulos-Web")),
    ):
        ruta = os.path.join(boveda, relativa) if boveda else ""
        if ruta and os.path.isdir(ruta):
            ok(f"✓ {nombre}: {ruta}")
        else:
            adv(f"✗ Carpeta no disponible para {nombre}: {ruta}")

# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Instala Polymatux y configura una bóveda Obsidian.")
    parser.add_argument(
        "--vault",
        help="Ruta de la bóveda Obsidian (opcional; si se omite, se abre el selector gráfico).",
    )
    args = parser.parse_args()

    print()
    print(f"{NEGRITA}{'='*60}{RESET}")
    print(f"{NEGRITA}   🧠 Polymatux — Instalador automático{RESET}")
    print(f"{NEGRITA}{'='*60}{RESET}")
    print()

    # 1. Entorno virtual
    print(f"{NEGRITA}▶ Paso 1/4: Entorno virtual y dependencias{RESET}")
    if not crear_entorno_virtual():
        error("No se pudo completar la instalación. Revisa los errores.")
        sys.exit(1)
    print()

    # 2. Seleccionar y validar la bóveda
    print(f"{NEGRITA}▶ Paso 2/4: Conectar bóveda de Obsidian{RESET}")
    if args.vault:
        boveda = validar_boveda_obsidian(args.vault)
        if boveda:
            ok(f"Bóveda de Obsidian seleccionada: {boveda}")
        else:
            error("La ruta indicada no existe o no contiene una carpeta .obsidian.")
    else:
        boveda = seleccionar_boveda_obsidian()
    if not boveda:
        error("No se seleccionó ninguna bóveda. La instalación no puede continuar.")
        sys.exit(1)
    preparar_carpetas_destino(boveda)
    print()

    # 3. Generar config.yaml
    print(f"{NEGRITA}▶ Paso 3/4: Generar configuración{RESET}")
    if not generar_config(boveda):
        error("La configuración no se actualizó. Vuelve a iniciar el instalador cuando quieras aplicarla.")
        sys.exit(1)
    print()

    # 4. Acceso directo
    print(f"{NEGRITA}▶ Paso 4/4: Acceso directo{RESET}")
    instalar_acceso_directo()
    print()

    # Verificación final
    verificar_rutas(boveda)
    print()

    # Resumen final
    print(f"{NEGRITA}{'='*60}{RESET}")
    print(f"{VERDE}{NEGRITA}   ✅ ¡Instalación completada!{RESET}")
    print(f"{NEGRITA}{'='*60}{RESET}")
    print()
    print("   Para iniciar Polymatux:")
    print(f"     {AZUL}python interfaz_polymatux.py{RESET}")
    print()
    print("   O busca Polymatux en el menú Inicio.")
    print("   También puedes usar el acceso directo del escritorio si lo creaste.")
    print()
    print(f"   {AMARILLO}📝 Notas:{RESET}")
    print("   - Si dejaste la API key vacía, edita 'config/config.yaml'")
    print("     y agrega tu clave de DeepSeek en 'apis.deepseek_key'.")
    print("   - Las rutas de Drive se sincronizan automáticamente")
    print("     entre todos tus dispositivos.")
    print()


if __name__ == "__main__":
    main()
