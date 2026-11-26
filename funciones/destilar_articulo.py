import yaml
import pyperclip
from llm_cliente import crear_cliente_deepseek
from formato_nota import INSTRUCCIONES_FILOSOFICAS, renderizar_nota


with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

CARPETA_DESTINO = config["rutas"]["carpeta_articulos"]


def procesar_con_deepseek(texto_articulo):
    cliente, modelo = crear_cliente_deepseek()
    instrucciones = f"""{INSTRUCCIONES_FILOSOFICAS}

ORIGEN: artículo escrito. Conserva la tesis y la arquitectura argumental del autor; distingue con claridad lo que sostiene el texto de tus resonancias interpretativas. Traduce al español cuando sea necesario. El desarrollo del artículo debe quedar entre 500 y 900 palabras si el original tiene esa extensión o más; si es más breve, respeta su longitud natural.

Devuelve exactamente estos campos, en este orden:
TITULO: título fiel a la fuente, claro y sugerente
TESIS_INTERPRETATIVA: una formulación breve que revele el núcleo de sentido, sin atribuir al autor más de lo que sostiene
SINTESIS: síntesis de 3 a 5 líneas
RECORRIDO: 3 a 6 viñetas que reconstruyan cómo avanza el argumento
CONCEPTOS: 4 a 7 viñetas; explica qué significa cada concepto en el artículo
RESONANCIAS: 1 a 4 viñetas de diálogo pertinente con pensadores u obras, o «Ninguna» si no hay una conexión sólida
TENSIONES: 2 a 4 viñetas con ambigüedades, paradojas o preguntas que la fuente deja abiertas
PREGUNTAS: 3 a 5 preguntas genuinas que inviten a continuar la reflexión, sin convertirlas en tareas
IDEAS_CLAVE: 3 a 6 términos breves separados por comas
ENTIDADES: personas y obras relevantes, separadas por comas; «Ninguna» si no hay
TEXTO_DESTILADO: desarrollo fiel y legible del artículo. Quita redundancias y conserva razonamientos, matices y ejemplos decisivos. No inventes citas textuales."""

    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": instrucciones},
            {"role": "user", "content": texto_articulo},
        ],
    )
    return respuesta.choices[0].message.content


def guardar_nota(contenido_procesado, fuente):
    return renderizar_nota(
        respuesta=contenido_procesado,
        fuente=fuente or "No especificada",
        tipo="articulo",
        carpeta_destino=CARPETA_DESTINO,
        max_palabras=900,
    )


if __name__ == "__main__":
    input("Copia el texto del artículo y presiona Enter aquí...")
    texto_copiado = pyperclip.paste()

    if not texto_copiado.strip():
        print("No hay texto en el portapapeles.")
    else:
        fuente = input("Pega la URL de origen (o presiona Enter para omitir): ").strip()
        print("Procesando con DeepSeek...")
        resultado = procesar_con_deepseek(texto_copiado)
        ruta_guardada = guardar_nota(resultado, fuente)
        print(f"\n¡Listo! Nota guardada en: {ruta_guardada}")
