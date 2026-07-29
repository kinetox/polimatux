import os
import yaml
import time
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

RUTA_BIBLIOTECA = config["rutas"]["carpeta_biblioteca_epub"]

def encontrar_archivos_epub(limite=5):
    archivos_encontrados = []
    for carpeta_actual, _, archivos in os.walk(RUTA_BIBLIOTECA):
        for archivo in archivos:
            if archivo.endswith(".epub"):
                archivos_encontrados.append(os.path.join(carpeta_actual, archivo))
                if len(archivos_encontrados) >= limite:
                    return archivos_encontrados
    return archivos_encontrados

def extraer_texto_epub(ruta_epub):
    libro = epub.read_epub(ruta_epub)
    texto_completo = ""

    for item in libro.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), "html.parser")
            texto_completo += soup.get_text() + "\n"

    return texto_completo

if __name__ == "__main__":
    print("Buscando archivos EPUB (prueba piloto, máximo 5)...")
    tiempo_inicio = time.time()

    archivos = encontrar_archivos_epub(limite=5)
    print(f"Encontré {len(archivos)} archivo(s) para la prueba.\n")

    for ruta in archivos:
        print(f"Procesando: {os.path.basename(ruta)}")
        try:
            texto = extraer_texto_epub(ruta)
            print(f"  -> Extraje {len(texto)} caracteres de texto.")
        except Exception as e:
            print(f"  -> Error al procesar este archivo: {e}")

    tiempo_total = time.time() - tiempo_inicio
    print(f"\nTiempo total para {len(archivos)} libro(s): {tiempo_total:.2f} segundos")
    print(f"Tiempo promedio por libro: {tiempo_total/len(archivos):.2f} segundos" if archivos else "")