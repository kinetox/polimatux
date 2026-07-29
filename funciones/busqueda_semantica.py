import os
import yaml
import lancedb
from functools import lru_cache

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

CARPETA_TRANSCRIPCIONES = config["rutas"]["carpeta_transcripciones"]
CARPETA_ARTICULOS = config["rutas"]["carpeta_articulos"]


@lru_cache(maxsize=1)
def obtener_modelo():
    """Carga el modelo de embeddings solo cuando se necesita (una sola vez)"""
    from sentence_transformers import SentenceTransformer
    print("Cargando modelo de embeddings...")
    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def obtener_db():
    """Conecta a LanceDB solo cuando se necesita"""
    return lancedb.connect("lancedb_material_externo")


def leer_notas_md(carpeta):
    notas = []
    if not os.path.exists(carpeta):
        return notas
    for archivo in os.listdir(carpeta):
        if archivo.endswith(".md"):
            ruta_completa = os.path.join(carpeta, archivo)
            with open(ruta_completa, "r", encoding="utf-8") as f:
                contenido = f.read()
            notas.append({"nombre_archivo": archivo, "ruta": ruta_completa, "contenido": contenido})
    return notas


def construir_indice():
    print("Leyendo notas de transcripciones y artículos...")
    todas_las_notas = leer_notas_md(CARPETA_TRANSCRIPCIONES) + leer_notas_md(CARPETA_ARTICULOS)

    if not todas_las_notas:
        print("No encontré notas en las carpetas configuradas.")
        return None

    modelo = obtener_modelo()
    db = obtener_db()
    datos = []
    for nota in todas_las_notas:
        vector = modelo.encode(nota["contenido"][:2000]).tolist()
        datos.append({
            "nombre_archivo": nota["nombre_archivo"],
            "ruta": nota["ruta"],
            "vector": vector
        })

    tabla = db.create_table("material_externo", data=datos, mode="overwrite")
    print(f"Índice construido con {len(datos)} nota(s).")
    return tabla


def buscar(pregunta, tabla):
    modelo = obtener_modelo()
    vector_pregunta = modelo.encode(pregunta).tolist()
    resultados = tabla.search(vector_pregunta).limit(5).to_list()
    return resultados


if __name__ == "__main__":
    tabla = construir_indice()
    if tabla:
        pregunta = input("\n¿Qué tema quieres buscar en tus transcripciones/artículos?: ")
        resultados = buscar(pregunta, tabla)

        print("\nNotas más relevantes encontradas:")
        for r in resultados:
            print(f"- {r['nombre_archivo']} (distancia: {r['_distance']:.4f})")
