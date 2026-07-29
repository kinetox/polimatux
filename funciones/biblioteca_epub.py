import os
import yaml
import time
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
import lancedb
from sentence_transformers import SentenceTransformer

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

RUTA_BIBLIOTECA = config["rutas"]["carpeta_biblioteca_epub"]

print("Cargando modelo de embeddings...")
modelo_embeddings = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

db = lancedb.connect("lancedb_biblioteca_personal")

def encontrar_archivos_epub():
    archivos_encontrados = []
    for carpeta_actual, _, archivos in os.walk(RUTA_BIBLIOTECA):
        for archivo in archivos:
            if archivo.endswith(".epub"):
                archivos_encontrados.append(os.path.join(carpeta_actual, archivo))
    return archivos_encontrados

def extraer_info_epub(ruta_epub):
    libro = epub.read_epub(ruta_epub)

    titulo = libro.get_metadata("DC", "title")
    titulo = titulo[0][0] if titulo else os.path.basename(ruta_epub)

    autor = libro.get_metadata("DC", "creator")
    autor = autor[0][0] if autor else "Autor desconocido"

    texto_completo = ""
    for item in libro.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), "html.parser")
            texto_completo += soup.get_text() + "\n"

    return titulo, autor, texto_completo

def construir_indice_biblioteca():
    print("Buscando archivos EPUB en tu biblioteca...")
    archivos = encontrar_archivos_epub()

    rutas_ya_indexadas = set()
    tabla_existente = None
    try:
        tabla_existente = db.open_table("biblioteca_personal")
        rutas_ya_indexadas = set(tabla_existente.to_pandas()["ruta"].tolist())
        print(f"Encontré un índice previo con {len(rutas_ya_indexadas)} libro(s) ya procesados.")
    except Exception:
        print("No hay índice previo, se creará uno nuevo.")

    archivos_nuevos = [a for a in archivos if a not in rutas_ya_indexadas]
    print(f"Libros nuevos por procesar: {len(archivos_nuevos)}\n")

    if not archivos_nuevos:
        print("No hay libros nuevos que indexar.")
        return tabla_existente

    datos_nuevos = []
    tiempo_inicio = time.time()

    for i, ruta in enumerate(archivos_nuevos):
        if i % 50 == 0:
            print(f"Procesando libro nuevo {i} de {len(archivos_nuevos)}...")
        try:
            titulo, autor, texto = extraer_info_epub(ruta)
            vector = modelo_embeddings.encode(texto[:3000]).tolist()
            datos_nuevos.append({
                "titulo": titulo,
                "autor": autor,
                "ruta": ruta,
                "vector": vector
            })
        except Exception as e:
            print(f"  -> Error con '{os.path.basename(ruta)}': {e}")
            continue

    if tabla_existente is None:
        tabla = db.create_table("biblioteca_personal", data=datos_nuevos, mode="overwrite")
    else:
        tabla_existente.add(datos_nuevos)
        tabla = tabla_existente

    tiempo_total = time.time() - tiempo_inicio
    print(f"\n¡Actualización completa! {len(datos_nuevos)} libro(s) nuevo(s) añadidos en {tiempo_total/60:.1f} minutos.")
    return tabla

def buscar(pregunta, tabla):
    vector_pregunta = modelo_embeddings.encode(pregunta).tolist()
    resultados = tabla.search(vector_pregunta).limit(20).to_list()
    return resultados

if __name__ == "__main__":
    tabla = construir_indice_biblioteca()
    if tabla:
        pregunta = input("\n¿Qué tema quieres buscar en tu biblioteca?: ")
        resultados = buscar(pregunta, tabla)

        print("\nLibros más relevantes encontrados:")
        for r in resultados:
            print(f"- \"{r['titulo']}\" de {r['autor']} (distancia: {r['_distance']:.4f})")