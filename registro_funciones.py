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


def envoltorio_destilar_articulo(fuente):
    import pyperclip
    from destilar_articulo import procesar_con_deepseek, guardar_nota
    texto_copiado = pyperclip.paste()
    if not texto_copiado.strip():
        return "Error: no hay texto en el portapapeles. Copia el articulo primero."
    resultado = procesar_con_deepseek(texto_copiado)
    ruta = guardar_nota(resultado, fuente)
    return f"Articulo destilado y guardado en:\n{ruta}"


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
        "necesita_entrada": True,
        "etiqueta_entrada": "Copia el artículo al portapapeles y pega aquí su URL:",
        "descripcion": "Destila el artículo copiado y conserva su URL en los metadatos",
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
    # ─── MULTIMEDIA ───────────────────────────────────────────────────────────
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
