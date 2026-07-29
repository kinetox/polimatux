#!/usr/bin/env python3
"""
Instalador de Polymatux — Sócrates de Silicio
===============================================
Detecta automáticamente las carpetas de Mnemosfera y biblioteca EPUB
en Google Drive, configura el entorno virtual y deja todo listo para usar.

Uso:
    python instalar_polymatux.py

Requisitos:
    - Python 3.10 o superior instalado
    - Google Drive Desktop sincronizado con las cuentas:
        * jorge3153047675@gmail.com  (Mnemosfera)
        * kinetox.libros@gmail.com   (Biblioteca EPUB)
"""

import os
import sys
import shutil
import subprocess
import glob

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
    """Crea el entorno virtual si no existe e instala dependencias."""
    ruta_venv = os.path.join(os.getcwd(), "venv")
    if os.path.exists(ruta_venv):
        ok("El entorno virtual ya existe.")
        return True

    info("Creando entorno virtual...")
    resultado = subprocess.run(
        [sys.executable, "-m", "venv", "venv"],
        capture_output=True, text=True
    )
    if resultado.returncode != 0:
        error(f"No se pudo crear el entorno virtual:\n{resultado.stderr}")
        return False
    ok("Entorno virtual creado.")

    # Determinar el Python del venv
    if sys.platform == "win32":
        python_venv = os.path.join(ruta_venv, "Scripts", "python.exe")
    else:
        python_venv = os.path.join(ruta_venv, "bin", "python")

    info("Instalando dependencias desde requirements.txt...")
    resultado = subprocess.run(
        [python_venv, "-m", "pip", "install", "-r", "requirements.txt"],
        capture_output=True, text=True
    )
    if resultado.returncode != 0:
        error(f"Error instalando dependencias:\n{resultado.stderr}")
        return False
    ok("Dependencias instaladas correctamente.")
    return True


# ─── Paso 2: Detectar carpetas de Drive ──────────────────────────────────────

def _carpetas_drive_usuario():
    """
    Busca todas las carpetas 'Mi unidad (*)' en el perfil del usuario.
    Retorna una lista de rutas absolutas.
    """
    usuario = os.environ.get("USERNAME", "")
    rutas_candidatas = [
        os.path.join("C:\\Users", usuario, "Mi unidad*"),
        os.path.join("C:\\Users", usuario, "Google Drive*"),
        os.path.join("C:\\Users", usuario, "Drive*"),
    ]
    encontradas = []
    for patron in rutas_candidatas:
        encontradas.extend(glob.glob(patron))
    return encontradas


def _buscar_boveda_obsidian(ruta_drive):
    """
    Busca recursivamente una carpeta que contenga '.obsidian/'
    dentro de la ruta de Drive dada.
    Retorna la ruta de la bóveda o None.
    """
    for raiz, dirs, _ in os.walk(ruta_drive):
        if ".obsidian" in dirs:
            return raiz
        # No bajar más de 3 niveles para no tardar
        if raiz.count(os.sep) - ruta_drive.count(os.sep) > 3:
            dirs.clear()
    return None


def detectar_mnemosfera():
    """
    Detecta automáticamente la bóveda de Obsidian (Mnemosfera)
    escaneando las carpetas de Google Drive.
    Retorna la ruta de la bóveda o None.
    """
    info("Buscando bóveda de Obsidian (Mnemosfera) en Google Drive...")
    drives = _carpetas_drive_usuario()

    if not drives:
        adv("No se encontraron carpetas de Google Drive.")
        return None

    for drive in drives:
        if not os.path.isdir(drive):
            continue
        boveda = _buscar_boveda_obsidian(drive)
        if boveda:
            ok(f"Bóveda encontrada: {boveda}")
            return boveda

    return None


def detectar_biblioteca_epub():
    """
    Busca la carpeta 'Biblioteca Calibre' dentro de las carpetas de Drive.
    Retorna la ruta o None.
    """
    info("Buscando biblioteca EPUB (Biblioteca Calibre) en Google Drive...")
    drives = _carpetas_drive_usuario()

    for drive in drives:
        if not os.path.isdir(drive):
            continue
        # Buscar 'Biblioteca Calibre' hasta 2 niveles de profundidad
        for raiz, dirs, _ in os.walk(drive):
            if "Biblioteca Calibre" in dirs:
                ruta = os.path.join(raiz, "Biblioteca Calibre")
                ok(f"Biblioteca EPUB encontrada: {ruta}")
                return ruta
            if raiz.count(os.sep) - drive.count(os.sep) > 2:
                dirs.clear()
    return None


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


# ─── Paso 3: Configurar config.yaml ──────────────────────────────────────────

def generar_config(boveda, ruta_epub):
    """
    Genera el archivo config/config.yaml con las rutas detectadas.
    Retorna True si se generó correctamente.
    """
    ruta_config = os.path.join(os.getcwd(), "config", "config.yaml")
    ruta_ejemplo = os.path.join(os.getcwd(), "config", "config.yaml.example")

    # Si ya existe, preguntar si sobrescribir
    if os.path.exists(ruta_config):
        if not preguntar_si_no("¿Ya existe config/config.yaml. ¿Sobrescribirlo?"):
            ok("Se mantiene el config.yaml existente.")
            return True

    # Rutas derivadas de la bóveda
    carpeta_transcripciones = os.path.join(boveda, "Oráculo Polymatux", "Transcripciones-YouTube")
    carpeta_articulos = os.path.join(boveda, "Oráculo Polymatux", "Articulos-Web")
    carpeta_minutas = os.path.join(os.getcwd(), "minutas_generadas")

    # Leer el ejemplo como plantilla
    if os.path.exists(ruta_ejemplo):
        with open(ruta_ejemplo, "r", encoding="utf-8") as f:
            plantilla = f.read()
    else:
        plantilla = """# Configuración de Polymatux
# Generado automáticamente por el instalador

dispositivo:
  nombre: "laptop-principal"
  modo_operacion: "hibrido"

rutas:
  boveda_obsidian: "{BOVEDA}"
  carpeta_transcripciones: "{TRANSCRIPCIONES}"
  carpeta_articulos: "{ARTICULOS}"
  carpeta_biblioteca_epub: "{EPUB}"
  carpeta_minutas: "{MINUTAS}"

motores:
  voz: "piper"
  intencion: "hibrido"

musica:
  fuente_default: "musicbee"

marca_agua:
  texto: "Creado con Polymatux, Socrates de Silicio"
  posicion: "pie_pagina"

apis:
  deepseek_key: "{API_KEY}"

ollama:
  url: "http://localhost:11434/v1"
  modelo_rapido: "qwen2.5:3b"
  modelo_preciso: "qwen2.5:3b"
"""

    # Pedir API key
    print()
    adv("Necesitas tu API key de DeepSeek para usar las funciones de IA.")
    api_key = input("Pega tu API key de DeepSeek (o presiona Enter para dejarlo vacío y editarlo después): ").strip()

    # Rellenar plantilla
    config_contenido = plantilla.format(
        BOVEDA=boveda,
        TRANSCRIPCIONES=carpeta_transcripciones,
        ARTICULOS=carpeta_articulos,
        EPUB=ruta_epub or "RUTA_A_BIBLIOTECA",
        MINUTAS=carpeta_minutas,
        API_KEY=api_key or "TU_CLAVE_AQUI"
    )

    # Escribir archivo
    os.makedirs(os.path.dirname(ruta_config), exist_ok=True)
    with open(ruta_config, "w", encoding="utf-8") as f:
        f.write(config_contenido)

    ok(f"config.yaml generado en: {ruta_config}")
    if not api_key:
        adv("⚠️  Recuerda editar config/config.yaml y poner tu API key de DeepSeek.")
    return True


# ─── Paso 4: Crear carpetas locales ──────────────────────────────────────────

def crear_carpetas_locales():
    """Crea las carpetas locales necesarias que no están en Drive."""
    carpetas = [
        os.path.join(os.getcwd(), "minutas_generadas"),
        os.path.join(os.getcwd(), "capturas_polymatux"),
    ]
    for carpeta in carpetas:
        if not os.path.exists(carpeta):
            os.makedirs(carpeta)
            ok(f"Carpeta creada: {carpeta}")
        else:
            ok(f"Carpeta ya existe: {carpeta}")


# ─── Paso 5: Instalar acceso directo ─────────────────────────────────────────

def instalar_acceso_directo():
    """Ejecuta el script de instalación de acceso directo si existe."""
    ruta_script = os.path.join(os.getcwd(), "instalar_acceso_directo.py")
    if not os.path.exists(ruta_script):
        adv("No se encontró 'instalar_acceso_directo.py'. Se omite.")
        return

    if preguntar_si_no("¿Quieres crear un acceso directo en el escritorio?"):
        info("Ejecutando instalador de acceso directo...")
        resultado = subprocess.run(
            [sys.executable, ruta_script],
            capture_output=True, text=True
        )
        if resultado.returncode == 0:
            ok("Acceso directo instalado.")
        else:
            adv(f"No se pudo instalar el acceso directo:\n{resultado.stderr}")


# ─── Paso 6: Verificar rutas ─────────────────────────────────────────────────

def verificar_rutas(boveda, ruta_epub):
    """Verifica que las rutas importantes existan."""
    print()
    info("Verificando rutas...")

    if boveda and os.path.exists(boveda):
        ok(f"✓ Bóveda Obsidian: {boveda}")
    else:
        adv(f"✗ Bóveda Obsidian no encontrada: {boveda}")

    if ruta_epub and os.path.exists(ruta_epub):
        ok(f"✓ Biblioteca EPUB: {ruta_epub}")
    elif ruta_epub:
        adv(f"✗ Biblioteca EPUB no encontrada: {ruta_epub}")
    else:
        adv("✗ Biblioteca EPUB no configurada")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    print()
    print(f"{NEGRITA}{'='*60}{RESET}")
    print(f"{NEGRITA}   🧠 Polymatux — Instalador automático{RESET}")
    print(f"{NEGRITA}{'='*60}{RESET}")
    print()

    # 1. Entorno virtual
    print(f"{NEGRITA}▶ Paso 1/6: Entorno virtual y dependencias{RESET}")
    if not crear_entorno_virtual():
        error("No se pudo completar la instalación. Revisa los errores.")
        sys.exit(1)
    print()

    # 2. Detectar Mnemosfera
    print(f"{NEGRITA}▶ Paso 2/6: Detectar Mnemosfera (bóveda Obsidian){RESET}")
    boveda = detectar_mnemosfera()
    if not boveda:
        adv("No se detectó automáticamente.")
        boveda = seleccionar_carpeta("Selecciona la carpeta de tu bóveda Obsidian (Mnemosfera)")
        if not boveda:
            error("No se seleccionó ninguna bóveda. La instalación no puede continuar.")
            sys.exit(1)
    print()

    # 3. Detectar biblioteca EPUB
    print(f"{NEGRITA}▶ Paso 3/6: Detectar biblioteca EPUB{RESET}")
    ruta_epub = detectar_biblioteca_epub()
    if not ruta_epub:
        adv("No se detectó automáticamente.")
        if preguntar_si_no("¿Quieres seleccionar la carpeta de biblioteca EPUB manualmente?"):
            ruta_epub = seleccionar_carpeta("Selecciona la carpeta 'Biblioteca Calibre'")
    if ruta_epub:
        ok(f"Biblioteca EPUB: {ruta_epub}")
    else:
        adv("Biblioteca EPUB no configurada. Puedes editarla después en config.yaml.")
    print()

    # 4. Generar config.yaml
    print(f"{NEGRITA}▶ Paso 4/6: Generar configuración{RESET}")
    generar_config(boveda, ruta_epub)
    print()

    # 5. Crear carpetas locales
    print(f"{NEGRITA}▶ Paso 5/6: Crear carpetas locales{RESET}")
    crear_carpetas_locales()
    print()

    # 6. Acceso directo
    print(f"{NEGRITA}▶ Paso 6/6: Acceso directo{RESET}")
    instalar_acceso_directo()
    print()

    # Verificación final
    verificar_rutas(boveda, ruta_epub)
    print()

    # Resumen final
    print(f"{NEGRITA}{'='*60}{RESET}")
    print(f"{VERDE}{NEGRITA}   ✅ ¡Instalación completada!{RESET}")
    print(f"{NEGRITA}{'='*60}{RESET}")
    print()
    print("   Para iniciar Polymatux:")
    print(f"     {AZUL}python interfaz_polymatux.py{RESET}")
    print()
    print("   O usa el acceso directo en el escritorio (si lo instalaste).")
    print()
    print(f"   {AMARILLO}📝 Notas:{RESET}")
    print("   - Si dejaste la API key vacía, edita 'config/config.yaml'")
    print("     y agrega tu clave de DeepSeek en 'apis.deepseek_key'.")
    print("   - Las rutas de Drive se sincronizan automáticamente")
    print("     entre todos tus dispositivos.")
    print()


if __name__ == "__main__":
    main()
