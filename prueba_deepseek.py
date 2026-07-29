import yaml
from openai import OpenAI

# Leer la configuración
with open("config/config.yaml", "r", encoding="utf-8") as archivo:
    config = yaml.safe_load(archivo)

clave_api = config["apis"]["deepseek_key"]

# Conectar con DeepSeek
cliente = OpenAI(api_key=clave_api, base_url="https://api.deepseek.com")

respuesta = cliente.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "user", "content": "Dime en una sola frase quién eres, respondiendo como si fueras Polymatux."}
    ]
)

print(respuesta.choices[0].message.content)