import os
import yaml

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

RUTA_BOVEDA = config["rutas"]["boveda_obsidian"]

def buscar_notas_por_nombre(termino_busqueda):
    resultados = []
    termino_busqueda = termino_busqueda.lower()

    for carpeta_actual, _, archivos in os.walk(RUTA_BOVEDA):
        for archivo in archivos:
            if archivo.endswith(".md") and termino_busqueda in archivo.lower():
                ruta_completa = os.path.join(carpeta_actual, archivo)
                resultados.append(ruta_completa)

    return resultados

def leer_contenido_nota(ruta_nota):
    with open(ruta_nota, "r", encoding="utf-8") as archivo:
        return archivo.read()

# Prueba directa
if __name__ == "__main__":
    termino = input("¿Qué palabra buscar en el nombre de tus notas?: ")
    print("\nBuscando en tu bóveda de Obsidian, esto puede tardar unos segundos...\n")

    encontrados = buscar_notas_por_nombre(termino)

    if not encontrados:
        print("No encontré notas con ese término en el nombre.")
    else:
        print(f"Encontré {len(encontrados)} nota(s):\n")
        for i, ruta in enumerate(encontrados[:10], 1):
            print(f"{i}. {os.path.basename(ruta)}")