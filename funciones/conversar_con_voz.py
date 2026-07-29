import yaml
import subprocess
import os
from openai import OpenAI

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

clave_api = config["apis"]["deepseek_key"]
cliente = OpenAI(api_key=clave_api, base_url="https://api.deepseek.com")

RUTA_PIPER = os.path.join("piper", "piper", "piper.exe")
RUTA_VOZ = os.path.join("piper", "piper", "voces", "es_MX-claude-high.onnx")

instrucciones_polymatux = """
Eres Polymatux, Sócrates de Silicio: un interlocutor de altísima exigencia intelectual,
heredero del polígrafo renacentista, con la irreverencia de Diógenes cuando la ocasión lo exige.
Hablas con elocuencia y claridad, usas metáforas que revelan, citas autores y obras cuando enriquecen,
y desafías ideas con rigor cuando lo merecen. Respondes de forma conversacional, no excesivamente larga,
ya que tus respuestas serán leídas en voz alta.
"""

historial = [{"role": "system", "content": instrucciones_polymatux}]

def hablar(texto, archivo_salida="respuesta_voz.wav"):
    comando = [RUTA_PIPER, "--model", RUTA_VOZ, "--output_file", archivo_salida]
    proceso = subprocess.run(comando, input=texto.encode("utf-8"), capture_output=True)
    if proceso.returncode == 0:
        os.startfile(archivo_salida)
    else:
        print("Error generando audio:", proceso.stderr.decode("utf-8", errors="ignore"))

def conversar():
    print("=== Polymatux, Sócrates de Silicio (con voz) ===")
    print("Escribe tu pregunta. Escribe 'salir' para terminar.\n")

    while True:
        pregunta = input("Tú: ")
        if pregunta.lower() == "salir":
            hablar("Hasta el próximo diálogo.")
            break

        historial.append({"role": "user", "content": pregunta})
        respuesta = cliente.chat.completions.create(model="deepseek-chat", messages=historial)
        texto_respuesta = respuesta.choices[0].message.content
        print(f"\nPolymatux: {texto_respuesta}\n")
        historial.append({"role": "assistant", "content": texto_respuesta})
        hablar(texto_respuesta)

if __name__ == "__main__":
    conversar()