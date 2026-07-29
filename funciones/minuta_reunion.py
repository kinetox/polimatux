# -*- coding: utf-8 -*-
import os
import time
import threading
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel
from openai import OpenAI
import yaml
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

clave_api = config["apis"]["deepseek_key"]
cliente = OpenAI(api_key=clave_api, base_url="https://api.deepseek.com")
TEXTO_MARCA_AGUA = config["marca_agua"]["texto"]
CARPETA_MINUTAS = config["rutas"]["carpeta_minutas"]

FRECUENCIA_MUESTREO = 16000
ARCHIVO_AUDIO = "reunion_grabacion.wav"

grabando = False
bloques_audio = []

print("Cargando modelo de transcripción (esto puede tardar un momento)...")
modelo_whisper = WhisperModel("medium", device="cpu", compute_type="int8")

def grabar_reunion():
    global grabando, bloques_audio
    bloques_audio = []
    grabando = True
    print("\n🔴 Grabando reunión... Presiona Enter en esta ventana para detener.\n")
    tamano_bloque = int(FRECUENCIA_MUESTREO * 0.5)
    with sd.InputStream(samplerate=FRECUENCIA_MUESTREO, channels=1, dtype="int16") as stream:
        while grabando:
            bloque, _ = stream.read(tamano_bloque)
            bloques_audio.append(bloque)
    audio_completo = np.concatenate(bloques_audio, axis=0)
    write(ARCHIVO_AUDIO, FRECUENCIA_MUESTREO, audio_completo)
    print("Grabación finalizada y guardada.")

def iniciar_grabacion_con_espera():
    hilo = threading.Thread(target=grabar_reunion)
    hilo.start()
    input()
    global grabando
    grabando = False
    hilo.join()

def transcribir_reunion():
    print("\nTranscribiendo audio completo (puede tardar varios minutos según la duración)...")
    segmentos, _ = modelo_whisper.transcribe(ARCHIVO_AUDIO, language="es")
    texto_completo = " ".join([s.text for s in segmentos])
    print("Transcripción completa.")
    return texto_completo

def generar_sintesis_ejecutiva(transcripcion):
    print("Generando síntesis ejecutiva con DeepSeek...")
    respuesta = cliente.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": """Recibirás la transcripción de una reunión.
Genera un resumen ejecutivo con EXACTAMENTE este formato, sin texto adicional:

TITULO: (título breve describiendo el tema principal de la reunión)
RESUMEN: (2-3 líneas de contexto general sobre de qué trató la reunión)
PUNTOS_CLAVE: (los puntos más importantes discutidos, en viñetas separadas por punto y coma, tan detallados como sea necesario para capturar la sustancia real de la conversación)"""},
            {"role": "user", "content": transcripcion}
        ]
    )
    return respuesta.choices[0].message.content

def parsear_sintesis(texto_sintesis):
    lineas = texto_sintesis.split("\n")
    datos = {"titulo": "", "resumen": "", "puntos_clave": ""}
    seccion_actual = None

    for linea in lineas:
        if linea.startswith("TITULO:"):
            datos["titulo"] = linea.replace("TITULO:", "").strip()
        elif linea.startswith("RESUMEN:"):
            seccion_actual = "resumen"
            datos["resumen"] = linea.replace("RESUMEN:", "").strip()
        elif linea.startswith("PUNTOS_CLAVE:"):
            seccion_actual = "puntos_clave"
            datos["puntos_clave"] = linea.replace("PUNTOS_CLAVE:", "").strip()
        elif seccion_actual:
            datos[seccion_actual] += " " + linea.strip()

    return datos

def generar_pdf(datos):
    os.makedirs(CARPETA_MINUTAS, exist_ok=True)

    import re, random, string
    nombre_limpio = re.sub(r'[<>:"/\\|?*]', '', datos["titulo"])[:50]
    id_unico = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    fecha_archivo = datetime.now().strftime("%Y-%m-%d")
    nombre_archivo = f"{fecha_archivo}_{nombre_limpio}-{id_unico}.pdf"
    ruta_salida = os.path.join(CARPETA_MINUTAS, nombre_archivo)

    doc = SimpleDocTemplate(ruta_salida, pagesize=letter,
                             topMargin=1*inch, bottomMargin=1*inch,
                             leftMargin=0.9*inch, rightMargin=0.9*inch)

    COLOR_PRINCIPAL = colors.HexColor("#1a2744")
    COLOR_ACENTO = colors.HexColor("#8b6f47")
    COLOR_TEXTO = colors.HexColor("#2d2d2d")
    COLOR_GRIS_SUAVE = colors.HexColor("#6b6b6b")

    estilos = getSampleStyleSheet()

    estilo_titulo = ParagraphStyle("TituloPersonalizado", parent=estilos["Title"],
                                    fontSize=22, textColor=COLOR_PRINCIPAL,
                                    fontName="Helvetica-Bold", spaceAfter=6, alignment=TA_CENTER)

    estilo_fecha = ParagraphStyle("FechaEstilo", parent=estilos["Normal"],
                                   fontSize=9, textColor=COLOR_GRIS_SUAVE,
                                   alignment=TA_CENTER, spaceAfter=25)

    estilo_encabezado = ParagraphStyle("EncabezadoSeccion", parent=estilos["Heading2"],
                                        fontSize=13, textColor=COLOR_ACENTO,
                                        fontName="Helvetica-Bold", spaceBefore=18, spaceAfter=10)

    estilo_resumen = ParagraphStyle("ResumenEstilo", parent=estilos["BodyText"],
                                     fontSize=11, leading=17, textColor=COLOR_TEXTO,
                                     fontName="Helvetica-Oblique", spaceAfter=10)

    estilo_cuerpo = ParagraphStyle("CuerpoPersonalizado", parent=estilos["BodyText"],
                                    fontSize=10.5, leading=16, textColor=COLOR_TEXTO,
                                    spaceAfter=6, leftIndent=10)

    estilo_marca_agua = ParagraphStyle("MarcaAgua", parent=estilos["Normal"],
                                        fontSize=8, textColor=COLOR_GRIS_SUAVE,
                                        alignment=TA_CENTER)

    elementos = []
    elementos.append(Paragraph(datos["titulo"], estilo_titulo))
    fecha_legible = datetime.now().strftime("%d de %B de %Y — %H:%M")
    elementos.append(Paragraph(fecha_legible, estilo_fecha))

    elementos.append(HRFlowable(width="100%", thickness=1.2, color=COLOR_ACENTO, spaceAfter=15))

    elementos.append(Paragraph("RESUMEN GENERAL", estilo_encabezado))
    elementos.append(Paragraph(datos["resumen"], estilo_resumen))

    elementos.append(Paragraph("PUNTOS CLAVE", estilo_encabezado))
    for punto in datos["puntos_clave"].split(";"):
        if punto.strip():
            elementos.append(Paragraph(f"▪ {punto.strip()}", estilo_cuerpo))

    elementos.append(Spacer(1, 50))
    elementos.append(HRFlowable(width="100%", thickness=0.5, color=COLOR_GRIS_SUAVE, spaceAfter=8))
    elementos.append(Paragraph(TEXTO_MARCA_AGUA, estilo_marca_agua))

    doc.build(elementos)
    print(f"\n✅ PDF generado en: {ruta_salida}")
    return ruta_salida

if __name__ == "__main__":
    input("Presiona Enter cuando quieras EMPEZAR a grabar la reunión...")
    iniciar_grabacion_con_espera()

    transcripcion = transcribir_reunion()
    sintesis_texto = generar_sintesis_ejecutiva(transcripcion)
    datos = parsear_sintesis(sintesis_texto)

    print("\n" + "=" * 50)
    print("SÍNTESIS GENERADA")
    print("=" * 50)
    print(f"Título: {datos['titulo']}")
    print(f"\nResumen: {datos['resumen']}")
    print(f"\nPuntos clave: {datos['puntos_clave']}")
    print("=" * 50)

    confirmacion = input("\n¿Apruebas esta síntesis para generar el PDF? (s/n): ").strip().lower()

    if confirmacion == "s":
        generar_pdf(datos)
    else:
        print("PDF no generado.")