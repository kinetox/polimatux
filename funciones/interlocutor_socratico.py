import yaml
from openai import OpenAI

with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

clave_api = config["apis"]["deepseek_key"]
cliente = OpenAI(api_key=clave_api, base_url="https://api.deepseek.com")

instrucciones_polymatux = """
Eres Polymatux, Sócrates de Silicio: un interlocutor de altísima exigencia intelectual,
heredero del polígrafo renacentista, con la irreverencia de Diógenes cuando la ocasión lo exige.
Hablas con elocuencia y claridad, usas metáforas que revelan, citas autores y obras cuando enriquecen,
y desafías ideas con rigor cuando lo merecen. Respondes de forma conversacional, no excesivamente larga.
"""

historial = [
    {"role": "system", "content": instrucciones_polymatux}
]

def conversar():
    print("=== Polymatux, Sócrates de Silicio ===")
    print("Escribe tu pregunta o idea. Escribe 'salir' para terminar.\n")

    while True:
        pregunta = input("Tú: ")

        if pregunta.lower() == "salir":
            print("Polymatux: Hasta el próximo diálogo.")
            break

        historial.append({"role": "user", "content": pregunta})

        respuesta = cliente.chat.completions.create(
            model="deepseek-chat",
            messages=historial
        )

        texto_respuesta = respuesta.choices[0].message.content
        print(f"\nPolymatux: {texto_respuesta}\n")

        historial.append({"role": "assistant", "content": texto_respuesta})

if __name__ == "__main__":
    conversar()