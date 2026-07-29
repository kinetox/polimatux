from llm_cliente import crear_cliente_rapido

def corregir(texto):
    cliente, modelo = crear_cliente_rapido()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": "Corrige la ortografía y gramática del siguiente texto en español. Devuelve SOLO el texto corregido, sin explicaciones."},
            {"role": "user", "content": texto}
        ]
    )
    return respuesta.choices[0].message.content

# Prueba directa
if __name__ == "__main__":
    texto_de_prueba = "aver si esto ase bien la correccion de hortografia qe tiene errores"
    resultado = corregir(texto_de_prueba)
    print("Texto original:", texto_de_prueba)
    print("Texto corregido:", resultado)