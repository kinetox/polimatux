"""Destila textos aportados directamente por el usuario en notas de Obsidian."""

import yaml

from formato_nota import INSTRUCCIONES_FILOSOFICAS, renderizar_nota
from llm_cliente import crear_cliente_deepseek


with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

CARPETA_DESTINO = config["rutas"]["carpeta_articulos"]


def procesar_con_deepseek(texto):
    if not texto or not texto.strip():
        raise ValueError("Pega el texto que quieres analizar.")

    cliente, modelo = crear_cliente_deepseek()

    instrucciones = f"""{INSTRUCCIONES_FILOSOFICAS}

ORIGEN: texto libre pegado por el usuario. Puede ser un fragmento, ensayo, apunte, carta o transcripción. No supongas autor, género ni contexto que el texto no permita reconocer. Distingue lo que el texto afirma de tus resonancias interpretativas. Si es breve, respeta su escala y no inventes contenido para alargarlo.

Devuelve exactamente estos campos, en este orden:
TITULO: título fiel al texto, claro y sugerente
TESIS_INTERPRETATIVA: una formulación breve que revele el núcleo de sentido, sin atribuir al texto más de lo que sostiene
SINTESIS: síntesis de 3 a 5 líneas
RECORRIDO: 3 a 6 viñetas que reconstruyan cómo avanza el pensamiento
CONCEPTOS: 4 a 7 viñetas; explica qué significa cada concepto en este texto
RESONANCIAS: 1 a 4 viñetas de diálogo pertinente con pensadores u obras, o «Ninguna» si no hay una conexión sólida
TENSIONES: 2 a 4 viñetas con ambigüedades, paradojas o preguntas que el texto deja abiertas
PREGUNTAS: 3 a 5 preguntas genuinas que inviten a continuar la reflexión, sin convertirlas en tareas
IDEAS_CLAVE: 3 a 6 términos breves separados por comas
ENTIDADES: personas y obras relevantes, separadas por comas; «Ninguna» si no hay
TEXTO_DESTILADO: desarrollo fiel, legible y proporcionado al original; conserva el movimiento de sus ideas, sus matices y ejemplos decisivos. No inventes citas textuales."""

    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": instrucciones},
            {"role": "user", "content": texto.strip()},
        ],
    )
    return respuesta.choices[0].message.content


def guardar_nota(contenido_procesado):
    return renderizar_nota(
        respuesta=contenido_procesado,
        fuente=None,
        tipo="texto",
        carpeta_destino=CARPETA_DESTINO,
        max_palabras=1200,
    )
