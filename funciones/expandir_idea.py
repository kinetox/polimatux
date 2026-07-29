from llm_cliente import crear_cliente_preciso

def expandir(idea_breve):
    cliente, modelo = crear_cliente_preciso()
    respuesta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": "Toma la siguiente idea breve o esquemática y desarróllala en un párrafo completo y bien redactado en español. Mantén la intención original, solo dale forma de prosa completa."},
            {"role": "user", "content": idea_breve}
        ]
    )
    return respuesta.choices[0].message.content

# Prueba directa
if __name__ == "__main__":
    print("Escribe la idea breve o esquema que quieres expandir:")
    idea = input()
    resultado = expandir(idea)
    print("\n=== Idea expandida, debes rersponder como un verdadero polimata lleno de sabiduria y conocimiento ===")
    print(resultado)