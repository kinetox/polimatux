from llm_cliente import crear_cliente_rapido

def resumir(texto):
    cliente, modelo = crear_cliente_rapido()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": "Resume el siguiente texto en 3 a 5 líneas claras y concisas, capturando solo las ideas centrales. Devuelve SOLO el resumen, sin explicaciones adicionales."},
            {"role": "user", "content": texto}
        ]
    )
    return respuesta.choices[0].message.content

# Prueba directa
if __name__ == "__main__":
    print("Pega el texto que quieres resumir:")
    texto_de_prueba = input()
    resultado = resumir(texto_de_prueba)
    print("\n=== Resumen ===")
    print(resultado)