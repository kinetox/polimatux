import lancedb
from sentence_transformers import SentenceTransformer

print("Cargando modelo de embeddings (la primera vez descarga el modelo, puede tardar)...")
modelo_embeddings = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

# Conectar (o crear) la base de datos de prueba
db = lancedb.connect("lancedb_prueba")

# Textos de ejemplo para probar la búsqueda semántica
textos_ejemplo = [
    "El búho es un animal nocturno que ve muy bien en la oscuridad.",
    "Sócrates enseñaba mediante preguntas, no mediante respuestas directas.",
    "La receta de pasta necesita agua hirviendo y sal.",
    "Diógenes vivía en un tonel y desafiaba las convenciones sociales.",
]

# Generar los vectores para cada texto
datos = []
for texto in textos_ejemplo:
    vector = modelo_embeddings.encode(texto).tolist()
    datos.append({"texto": texto, "vector": vector})

# Crear (o reemplazar) la tabla con estos datos
tabla = db.create_table("prueba", data=datos, mode="overwrite")

print("Base de datos creada con éxito.\n")

# Ahora probamos una búsqueda semántica
pregunta = input("Escribe una pregunta o tema para buscar: ")
vector_pregunta = modelo_embeddings.encode(pregunta).tolist()

resultados = tabla.search(vector_pregunta).limit(2).to_list()

print("\nResultados más relevantes encontrados:")
for r in resultados:
    print(f"- {r['texto']} (distancia: {r['_distance']:.4f})")