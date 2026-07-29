import sys
sys.path.append("funciones")

# ─── Importaciones perezosas (se cargan solo cuando se usan) ──────────────────

def _importar(modulo):
    """Importa un módulo bajo demanda"""
    return __import__(modulo)


# ─── Envoltorios para funciones con parámetros compuestos ─────────────────────

def envoltorio_corregir(texto):
    from corregir_texto import corregir
    return corregir(texto)

def envoltorio_traducir(texto):
    from traducir import traducir
    return traducir(texto)

def envoltorio_resumir(texto):
    from resumir import resumir
    return resumir(texto)

def envoltorio_expandir(texto):
    from expandir_idea import expandir
    return expandir(texto)

def envoltorio_diferenciador(texto_combinado):
    from diferenciador import comparar_textos
    partes = texto_combinado.split("|||")
    if len(partes) != 2:
        return "Error: separa los dos textos con ||| entre ellos"
    return comparar_textos(partes[0].strip(), partes[1].strip())


def envoltorio_buscar_web(texto):
    from buscar_web import buscar_web as buscar_web_original
    # Si el usuario especifica motor con |||, usarlo. Si no, Google por defecto.
    if "|||" in texto:
        partes = texto.split("|||")
        motor = partes[0].strip()
        consulta = "|||".join(partes[1:]).strip()
    else:
        motor = "google"
        consulta = texto.strip()
    buscar_web_original(motor, consulta)
    return f"🔍 Buscando '{consulta}' en {motor}..."


def envoltorio_respaldo(texto_combinado):
    from respaldo import hacer_respaldo
    partes = texto_combinado.split("|||")
    if len(partes) != 2:
        return "Error: escribe 'ruta_origen|||ruta_destino'"
    resultado = hacer_respaldo(partes[0].strip(), partes[1].strip())
    return resultado


def envoltorio_consultar_mnemosfera(termino):
    import os
    from consultar_mnemosfera import buscar_notas_por_nombre
    resultados = buscar_notas_por_nombre(termino)
    if not resultados:
        return f"No encontre notas con '{termino}' en el nombre."
    salida = f"Encontre {len(resultados)} nota(s):\n\n"
    for i, ruta in enumerate(resultados[:10], 1):
        nombre = os.path.basename(ruta)
        salida += f"{i}. {nombre}\n"
    if len(resultados) > 10:
        salida += f"\n... y {len(resultados) - 10} mas."
    return salida


def envoltorio_busqueda_semantica_externa(consulta):
    try:
        from busqueda_semantica import construir_indice, buscar
        tabla = construir_indice()
        if tabla is None:
            return "No hay datos indexados en las carpetas de transcripciones/articulos."
        resultados = buscar(consulta, tabla)
        if not resultados:
            return "No se encontraron resultados relevantes."
        salida = "Resultados de busqueda semantica (material externo):\n\n"
        for r in resultados:
            salida += f"Archivo: {r['nombre_archivo']} (distancia: {r['_distance']:.4f})\n"
        return salida
    except Exception as e:
        return f"Error en busqueda semantica: {e}"


def envoltorio_busqueda_semantica_mnemos(consulta):
    try:
        from busqueda_semantica_mnemosfera import construir_indice, buscar
        tabla = construir_indice()
        if tabla is None:
            return "No se pudo construir el indice de Mnemosfera."
        resultados = buscar(consulta, tabla)
        if not resultados:
            return "No se encontraron resultados relevantes en tu Mnemosfera."
        salida = "Resultados de busqueda semantica (Mnemosfera):\n\n"
        for r in resultados:
            salida += f"Nota: {r['nombre_archivo']} (distancia: {r['_distance']:.4f})\n"
        return salida
    except Exception as e:
        return f"Error en busqueda semantica de Mnemosfera: {e}"


def envoltorio_hablar(texto):
    from hablar import hablar
    hablar(texto)
    return "Audio generado y reproduciendose."


def envoltorio_leer_portapapeles():
    from leer_en_voz import leer_portapapeles
    leer_portapapeles()
    return "Leyendo portapapeles en voz alta."


# (eliminada: envoltorio_captura_pantalla no se usa)


def envoltorio_extraer_texto(ruta_imagen):
    try:
        from extraer_texto_imagen import extraer_texto
        texto = extraer_texto(ruta_imagen)
        return f"Texto extraido:\n\n{texto}"
    except Exception as e:
        return f"Error al procesar la imagen: {e}"


def envoltorio_reproducir_musica(consulta):
    from reproducir_musica import reproducir_youtube_music
    reproducir_youtube_music(consulta)
    return f"Buscando '{consulta}' en YouTube Music..."


def envoltorio_transcribir_youtube(url):
    try:
        from transcribir_youtube import extraer_id_video, obtener_transcripcion_cruda, procesar_con_deepseek, guardar_nota
        id_video = extraer_id_video(url)
        if not id_video:
            return "Error: no pude identificar el video en esa URL."
        transcripcion = obtener_transcripcion_cruda(id_video)
        resultado = procesar_con_deepseek(transcripcion)
        ruta = guardar_nota(resultado, url)
        return f"Transcripcion completada.\nNota guardada en: {ruta}"
    except Exception as e:
        return f"Error al transcribir YouTube: {e}"


def envoltorio_abrir_aplicacion(nombre):
    from abrir_aplicacion import abrir_aplicacion
    import io, contextlib
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        resultado = abrir_aplicacion(nombre)
    texto_salida = salida.getvalue()
    if resultado and "Error" in resultado:
        return resultado
    if texto_salida:
        return texto_salida.strip()
    return f"Intentando abrir '{nombre}'..."


def envoltorio_cambiar_energia(plan):
    from gestion_energia import cambiar_plan_energia
    cambiar_plan_energia(plan)
    return f"Plan de energia cambiado a: {plan}"


def envoltorio_mostrar_historial():
    import pyperclip
    import sqlite3
    from datetime import datetime

    # 1. Capturar lo que hay AHORA en el portapapeles
    portapapeles_actual = pyperclip.paste().strip()

    # 2. Guardarlo automáticamente en el historial (si no está vacío y es diferente del último)
    conn = sqlite3.connect("historial_portapapeles.db")
    cur = conn.cursor()
    if portapapeles_actual:
        cur.execute("SELECT contenido FROM historial ORDER BY id DESC LIMIT 1")
        ultimo = cur.fetchone()
        if not ultimo or ultimo[0] != portapapeles_actual:
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("INSERT INTO historial (contenido, fecha) VALUES (?, ?)",
                       (portapapeles_actual, fecha))
            conn.commit()

    # 3. Obtener historial completo
    cur.execute("SELECT contenido, fecha FROM historial ORDER BY id DESC LIMIT 10")
    resultados = cur.fetchall()
    conn.close()

    lineas = []
    lineas.append("=" * 60)
    lineas.append("   📋 PORTAPAPELES")
    lineas.append("=" * 60)

    # Mostrar el contenido actual del portapapeles primero
    if portapapeles_actual:
        lineas.append("\n📌 CONTENIDO ACTUAL:")
        lineas.append(portapapeles_actual)
        lineas.append("─" * 40)
    else:
        lineas.append("\n📌 Portapapeles vacío.")

    # Mostrar historial guardado COMPLETO (sin recortar)
    if resultados:
        lineas.append(f"\n📜 HISTORIAL ({len(resultados)} elementos guardados):")
        for i, (contenido, fecha) in enumerate(resultados, 1):
            lineas.append(f"\n─── #{i} — {fecha} ───")
            lineas.append(contenido)
            lineas.append("─" * 40)
    else:
        lineas.append("\n📜 No hay historial guardado aún.")

    lineas.append("=" * 60)
    return "\n".join(lineas)


def envoltorio_destilar_articulo():
    import pyperclip
    from destilar_articulo import procesar_con_deepseek, guardar_nota
    texto_copiado = pyperclip.paste()
    if not texto_copiado.strip():
        return "Error: no hay texto en el portapapeles. Copia el articulo primero."
    resultado = procesar_con_deepseek(texto_copiado)
    ruta = guardar_nota(resultado, "Portapapeles")
    return f"Articulo destilado y guardado en:\n{ruta}"


def envoltorio_nota_voz():
    """Ejecuta nota de voz en terminal separada (usa microfono)"""
    import subprocess, os
    ruta = os.path.join(os.path.dirname(__file__) or ".", "funciones", "nota_de_voz.py")
    if not os.path.exists(ruta):
        ruta = os.path.join(os.getcwd(), "funciones", "nota_de_voz.py")
    python_exe = r"C:\Proyectos\Polymatux\venv\Scripts\python.exe"
    ps_cmd = f'Start-Process -WindowStyle Normal -FilePath cmd.exe -ArgumentList "/k","{python_exe} -X utf8 -u {ruta}"'
    subprocess.Popen(['powershell', '-NoProfile', '-Command', ps_cmd], shell=False)
    return "Nota de voz iniciada en ventana separada."


def _ejecutar_en_terminal(script_name):
    """Ejecuta un script de Python en una nueva ventana de terminal"""
    import subprocess, os
    ruta = os.path.join(os.path.dirname(__file__) or ".", "funciones", script_name)
    if not os.path.exists(ruta):
        ruta = os.path.join(os.getcwd(), "funciones", script_name)
    python_exe = r"C:\Proyectos\Polymatux\venv\Scripts\python.exe"
    ps_cmd = f'Start-Process -WindowStyle Normal -FilePath cmd.exe -ArgumentList "/k","{python_exe} -X utf8 -u {ruta}"'
    subprocess.Popen(['powershell', '-NoProfile', '-Command', ps_cmd], shell=False)
    return "Iniciado en ventana separada."


def envoltorio_conversar_socratico():
    return _ejecutar_en_terminal("interlocutor_socratico.py")


def envoltorio_conversar_voz():
    return _ejecutar_en_terminal("conversar_con_voz.py")


def envoltorio_dictado_directo():
    """Ejecuta dictado directo (graba, transcribe y pega donde está el cursor)"""
    from dictado_directo import dictar
    dictar()
    return "✅ Dictado completado."


def envoltorio_minuta_reunion():
    """Ejecuta minuta de reunion en terminal separada"""
    import subprocess, os, sys as _sys
    ruta = os.path.join(os.path.dirname(__file__) or ".", "funciones", "minuta_reunion.py")
    if not os.path.exists(ruta):
        ruta = os.path.join(os.getcwd(), "funciones", "minuta_reunion.py")
    # Ruta fija al Python del venv (donde está instalado numpy)
    python_exe = r"C:\Proyectos\Polymatux\venv\Scripts\python.exe"
    # PowerShell Start-Process abre cmd.exe con python -X utf8
    ps_cmd = f'Start-Process -WindowStyle Normal -FilePath cmd.exe -ArgumentList "/k","{python_exe} -X utf8 -u {ruta}"'
    subprocess.Popen(['powershell', '-NoProfile', '-Command', ps_cmd], shell=False)
    return "Minuta de reunion iniciada en ventana separada."


def envoltorio_conversar_por_voz_completa():
    return _ejecutar_en_terminal("polymatux_voz_completa.py")


# ─── CATALOGO COMPLETO ────────────────────────────────────────────────────────

CATALOGO = {
    # ─── TEXTO ────────────────────────────────────────────────────────────────
    "Correccion de texto": {
        "funcion": envoltorio_corregir,
        "necesita_entrada": True,
        "etiqueta_entrada": "Pega el texto que quieres corregir:",
        "descripcion": "Corrige ortografia y gramatica usando DeepSeek",
        "categoria": "Texto"
    },
    "Traduccion": {
        "funcion": envoltorio_traducir,
        "necesita_entrada": True,
        "etiqueta_entrada": "Pega el texto a traducir (se traducirá al espanol):",
        "descripcion": "Traduce texto a espanol usando DeepSeek",
        "categoria": "Texto"
    },
    "Resumir": {
        "funcion": envoltorio_resumir,
        "necesita_entrada": True,
        "etiqueta_entrada": "Pega el texto que quieres resumir:",
        "descripcion": "Resume un texto largo en 3-5 lineas concisas",
        "categoria": "Texto"
    },
    "Expandir idea": {
        "funcion": envoltorio_expandir,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe la idea breve o esquema a expandir:",
        "descripcion": "Convierte una idea breve en un parrafo completo y bien redactado",
        "categoria": "Texto"
    },
    "Destilar articulo (desde portapapeles)": {
        "funcion": envoltorio_destilar_articulo,
        "necesita_entrada": False,
        "descripcion": "Copia un articulo web y lo destila en una nota estructurada",
        "categoria": "Texto"
    },

    # ─── BUSQUEDA ─────────────────────────────────────────────────────────────
    "Buscar en web": {
        "funcion": envoltorio_buscar_web,
        "necesita_entrada": True,
        "etiqueta_entrada": "¿Qué quieres buscar? (Por defecto en Google. Usa 'youtube|||consulta' para YouTube):",
        "descripcion": "Abre busqueda en Google (o YouTube si especificas 'youtube|||')",
        "categoria": "Busqueda"
    },
    "Consultar Mnemosfera (por nombre)": {
        "funcion": envoltorio_consultar_mnemosfera,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe el termino a buscar en los nombres de tus notas de Obsidian:",
        "descripcion": "Busca notas en tu boveda de Obsidian por nombre de archivo",
        "categoria": "Busqueda"
    },
    "Busqueda semantica (transcripciones/articulos)": {
        "funcion": envoltorio_busqueda_semantica_externa,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe tu consulta para buscar semanticamente en transcripciones y articulos:",
        "descripcion": "Busca por significado en tu material externo indexado",
        "categoria": "Busqueda"
    },
    "Busqueda semantica (Mnemosfera)": {
        "funcion": envoltorio_busqueda_semantica_mnemos,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe tu consulta para buscar semanticamente en toda tu Mnemosfera:",
        "descripcion": "Busca por significado en toda tu boveda de Obsidian",
        "categoria": "Busqueda"
    },

    # ─── VOZ ──────────────────────────────────────────────────────────────────
    "Hablar en voz alta": {
        "funcion": envoltorio_hablar,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe el texto que quieres que Polymatux diga en voz alta:",
        "descripcion": "Convierte texto a voz usando Piper TTS",
        "categoria": "Voz"
    },
    "Leer portapapeles en voz alta": {
        "funcion": envoltorio_leer_portapapeles,
        "necesita_entrada": False,
        "descripcion": "Lee en voz alta el texto que tengas copiado en el portapapeles",
        "categoria": "Voz"
    },
    "Nota de voz estructurada": {
        "funcion": envoltorio_nota_voz,
        "necesita_entrada": False,
        "descripcion": "Graba una reflexion por voz y la guarda estructurada en tu Mnemosfera",
        "categoria": "Voz"
    },
    "Conversacion por voz (texto a voz)": {
        "funcion": envoltorio_conversar_voz,
        "necesita_entrada": False,
        "descripcion": "Conversa con Polymatux escribiendo y escuchando respuestas en voz",
        "categoria": "Voz"
    },
    "Conversacion completa por voz": {
        "funcion": envoltorio_conversar_por_voz_completa,
        "necesita_entrada": False,
        "descripcion": "Habla con Polymatux usando microfono y el te responde con su voz",
        "categoria": "Voz"
    },
    "Dictado directo": {
        "funcion": envoltorio_dictado_directo,
        "necesita_entrada": False,
        "descripcion": "Dicta por voz y el texto aparece donde tengas el cursor",
        "categoria": "Voz"
    },

    # ─── MULTIMEDIA ───────────────────────────────────────────────────────────
    "Extraer texto de imagen (OCR)": {
        "funcion": envoltorio_extraer_texto,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe la ruta completa de la imagen (ej: C:/ruta/imagen.png):",
        "descripcion": "Extrae texto de una imagen usando Tesseract OCR",
        "categoria": "Multimedia"
    },
    "Reproducir musica": {
        "funcion": envoltorio_reproducir_musica,
        "necesita_entrada": True,
        "etiqueta_entrada": "Que musica quieres escuchar?:",
        "descripcion": "Busca y reproduce musica en YouTube Music",
        "categoria": "Multimedia"
    },
    "Transcribir video de YouTube": {
        "funcion": envoltorio_transcribir_youtube,
        "necesita_entrada": True,
        "etiqueta_entrada": "Pega la URL del video de YouTube:",
        "descripcion": "Extrae, procesa con DeepSeek y guarda la transcripcion como nota",
        "categoria": "Multimedia"
    },

    # ─── SISTEMA ──────────────────────────────────────────────────────────────
    "Abrir aplicacion": {
        "funcion": envoltorio_abrir_aplicacion,
        "necesita_entrada": True,
        "etiqueta_entrada": "Que aplicacion quieres abrir? (calculadora, bloc de notas, paint, chrome, word, excel, explorador, ...):",
        "descripcion": "Abre aplicaciones del sistema (soporta +30 apps y dictado por voz)",
        "categoria": "Sistema"
    },
    "Gestion de energia": {
        "funcion": envoltorio_cambiar_energia,
        "necesita_entrada": True,
        "etiqueta_entrada": "A que plan cambiar? (ahorro / equilibrado / rendimiento):",
        "descripcion": "Cambia el plan de energia de Windows",
        "categoria": "Sistema"
    },
    "Respaldo de carpeta": {
        "funcion": envoltorio_respaldo,
        "necesita_entrada": True,
        "etiqueta_entrada": "Escribe 'ruta_origen|||ruta_destino' (ej: C:\\Users\\Usuario\\Documentos|||D:\\Respaldos):",
        "descripcion": "Hace una copia de seguridad completa de una carpeta",
        "categoria": "Sistema"
    },
    "Historial de portapapeles": {
        "funcion": envoltorio_mostrar_historial,
        "necesita_entrada": False,
        "descripcion": "Muestra los ultimos 10 elementos copiados al portapapeles",
        "categoria": "Sistema"
    },

    # ─── ANALISIS ─────────────────────────────────────────────────────────────
    "Comparar dos textos": {
        "funcion": envoltorio_diferenciador,
        "necesita_entrada": True,
        "etiqueta_entrada": "Pega ambos textos separados por ||| (ej: texto uno|||texto dos):",
        "descripcion": "Compara dos textos y explica sus diferencias conceptuales",
        "categoria": "Analisis"
    },
    "Interlocutor socratico (texto)": {
        "funcion": envoltorio_conversar_socratico,
        "necesita_entrada": False,
        "descripcion": "Conversa libremente con Polymatux sobre cualquier tema por escrito",
        "categoria": "Analisis"
    },
    "Minuta de reunion (audio a PDF)": {
        "funcion": envoltorio_minuta_reunion,
        "necesita_entrada": False,
        "descripcion": "Graba una reunion, la transcribe y genera una minuta profesional en PDF",
        "categoria": "Analisis"
    },
}


def obtener_por_categoria():
    """Devuelve el catalogo organizado por categorias"""
    categorias = {}
    for nombre, info in CATALOGO.items():
        cat = info.get("categoria", "General")
        if cat not in categorias:
            categorias[cat] = []
        categorias[cat].append((nombre, info))
    return categorias
