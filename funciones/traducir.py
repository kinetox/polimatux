from llm_cliente import crear_cliente_preciso

def traducir(texto, idioma_destino="español"):
    cliente, modelo = crear_cliente_preciso()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": f"Traduce el siguiente texto a {idioma_destino}. Devuelve SOLO la traducción, sin explicaciones ni comillas adicionales."},
            {"role": "user", "content": texto}
        ]
    )
    return respuesta.choices[0].message.content

# Prueba directa
if __name__ == "__main__":
    texto_de_prueba = input("Escribe el texto a traducir: ")
    idioma = input("¿A qué idioma? (Enter para español): ").strip()
    if idioma == "":
        idioma = "español"
    resultado = traducir(texto_de_prueba, idioma)
    print("Traducción:", resultado)