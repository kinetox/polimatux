import os
import yaml
import lancedb
from functools import lru_cache

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

RUTA_BOVEDA = config["rutas"]["boveda_obsidian"]


@lru_cache(maxsize=1)
def obtener_modelo():
    """Carga el modelo de embeddings solo cuando se necesita (una sola vez)"""
    from sentence_transformers import SentenceTransformer
    print("Cargando modelo de embeddings...")
    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def obtener_db():
    """Conecta a LanceDB solo cuando se necesita"""
    return lancedb.connect("lancedb_mnemosfera")


def leer_todas_las_notas():
    notas = []
    for carpeta_actual, _, archivos in os.walk(RUTA_BOVEDA):
        for archivo in archivos:
            if archivo.endswith(".md"):
                ruta_completa = os.path.join(carpeta_actual, archivo)
                try:
                    with open(ruta_completa, "r", encoding="utf-8") as f:
                        contenido = f.read()
                    notas.append({"nombre_archivo": archivo, "ruta": ruta_completa, "contenido": contenido})
                except Exception:
                    continue
    return notas


def construir_indice():
    print("Leyendo todas las notas de tu bóveda de Obsidian (esto puede tardar varios minutos)...")
    todas_las_notas = leer_todas_las_notas()
    print(f"Encontré {len(todas_las_notas)} notas en total. Generando índice semántico...")

    modelo = obtener_modelo()
    db = obtener_db()
    datos = []
    for i, nota in enumerate(todas_las_notas):
        if i % 50 == 0:
            print(f"Procesando nota {i} de {len(todas_las_notas)}...")
        vector = modelo.encode(nota["contenido"][:2000]).tolist()
        datos.append({
            "nombre_archivo": nota["nombre_archivo"],
            "ruta": nota["ruta"],
            "vector": vector
        })

    tabla = db.create_table("mnemosfera", data=datos, mode="overwrite")
    print(f"\nÍndice de Mnemosfera construido con {len(datos)} nota(s).")
    return tabla


def buscar(pregunta, tabla):
    modelo = obtener_modelo()
    vector_pregunta = modelo.encode(pregunta).tolist()
    resultados = tabla.search(vector_pregunta).limit(5).to_list()
    return resultados


if __name__ == "__main__":
    tabla = construir_indice()
    if tabla:
        pregunta = input("\n¿Qué tema quieres buscar en tu Mnemosfera?: ")
        resultados = buscar(pregunta, tabla)

        print("\nNotas más relevantes encontradas:")
        for r in resultados:
            print(f"- {r['nombre_archivo']} (distancia: {r['_distance']:.4f})")
