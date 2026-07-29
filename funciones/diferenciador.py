from llm_cliente import crear_cliente_preciso

def comparar_textos(texto_a, texto_b):
    cliente, modelo = crear_cliente_preciso()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": """Compara los siguientes dos textos y explica en viñetas breves
en qué difieren conceptualmente (no solo en palabras, sino en intención, enfoque o significado).
Sé conciso y directo."""},
            {"role": "user", "content": f"TEXTO A:\n{texto_a}\n\nTEXTO B:\n{texto_b}"}
        ]
    )
    return respuesta.choices[0].message.content

# Prueba directa
if __name__ == "__main__":
    print("Pega el primer texto (Texto A):")
    texto_a = input()
    print("\nPega el segundo texto (Texto B):")
    texto_b = input()

    resultado = comparar_textos(texto_a, texto_b)
    print("\n=== Diferencias encontradas ===")
    print(resultado)