import os
import re
import yaml
import pyperclip
from llm_cliente import crear_cliente_deepseek

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

CARPETA_DESTINO = config["rutas"]["carpeta_articulos"]

def procesar_con_deepseek(texto_articulo):
    cliente, modelo = crear_cliente_deepseek()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": """Recibirás el texto de un artículo web (posiblemente en inglés u otro idioma).
TRADÚCELO COMPLETAMENTE AL ESPAÑOL y luego genera el análisis en español.

Genera una respuesta con EXACTAMENTE este formato, sin texto adicional, TODO EN ESPAÑOL:

TITULO: (un título descriptivo en español según la temática real del artículo)
SINTESIS: (3 a 5 líneas en español resumiendo lo esencial)
IDEAS_CLAVE: (entre 3 y 5 palabras clave en español de un solo término cada una, separadas por comas, sin nombres propios)
ENTIDADES: (nombres propios relevantes: autores, científicos, personas, obras mencionadas. Separados por comas. Si no hay, escribe "Ninguna")
TEXTO_PROCESADO: (el texto del artículo TRADUCIDO AL ESPAÑOL, pulido de errores obvios si los hay, entre 500 y 900 palabras si el original es más largo, condensando de forma inteligente preservando los argumentos centrales)"""},
            {"role": "user", "content": texto_articulo}
        ]
    )
    return respuesta.choices[0].message.content

def guardar_nota(contenido_procesado, fuente):
    lineas = contenido_procesado.split("\n")
    titulo, sintesis, ideas_clave, entidades, texto_procesado = "", "", "", "", ""
    seccion_actual = None

    for linea in lineas:
        if linea.startswith("TITULO:"):
            titulo = linea.replace("TITULO:", "").strip()
        elif linea.startswith("SINTESIS:"):
            seccion_actual = "sintesis"
            sintesis = linea.replace("SINTESIS:", "").strip()
        elif linea.startswith("IDEAS_CLAVE:"):
            seccion_actual = "ideas"
            ideas_clave = linea.replace("IDEAS_CLAVE:", "").strip()
        elif linea.startswith("ENTIDADES:"):
            seccion_actual = "entidades"
            entidades = linea.replace("ENTIDADES:", "").strip()
        elif linea.startswith("TEXTO_PROCESADO:"):
            seccion_actual = "texto"
            texto_procesado = linea.replace("TEXTO_PROCESADO:", "").strip()
        elif seccion_actual == "sintesis":
            sintesis += " " + linea.strip()
        elif seccion_actual == "texto":
            texto_procesado += " " + linea.strip()

    nombre_archivo_limpio = re.sub(r'[<>:"/\\|?*]', '', titulo)[:60]
    ideas_clave_enlazadas = ", ".join([f"[[{p.strip()}]]" for p in ideas_clave.split(",") if p.strip()])

    if entidades.strip().lower() == "ninguna":
        entidades_enlazadas = "Ninguna"
    else:
        entidades_enlazadas = ", ".join([f"[[{item.strip()}]]" for item in entidades.split(",") if item.strip()])

    import random, string
    id_unico = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    nombre_archivo = f"{nombre_archivo_limpio}-{id_unico}.md"

    os.makedirs(CARPETA_DESTINO, exist_ok=True)
    ruta_completa = os.path.join(CARPETA_DESTINO, nombre_archivo)

    contenido_md = f"""# {titulo}

## Síntesis rápida

{sintesis}

## Artículo

{texto_procesado}

---

**Fuente:** {fuente}
**Ideas clave:** {ideas_clave_enlazadas}
**Entidades:** {entidades_enlazadas}
"""

    with open(ruta_completa, "w", encoding="utf-8") as archivo:
        archivo.write(contenido_md)

    return ruta_completa

if __name__ == "__main__":
    input("Selecciona y copia (Ctrl+C) el texto del artículo que quieres destilar, luego presiona Enter aquí...")
    texto_copiado = pyperclip.paste()

    if not texto_copiado.strip():
        print("No hay texto en el portapapeles.")
    else:
        fuente = input("Pega la URL de origen (o presiona Enter para omitir): ").strip() or "No especificada"
        print("Procesando con DeepSeek...")
        resultado = procesar_con_deepseek(texto_copiado)
        ruta_guardada = guardar_nota(resultado, fuente)
        print(f"\n¡Listo! Nota guardada en: {ruta_guardada}")