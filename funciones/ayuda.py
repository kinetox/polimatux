catalogo_funciones = {
    "Corrección de texto": {
        "archivo": "corregir_texto.py",
        "ejemplo": "Corrige la ortografía de un texto que le pases"
    },
    "Traducción": {
        "archivo": "traducir.py",
        "ejemplo": "Traduce un texto a otro idioma"
    },
    "Resumir": {
        "archivo": "resumir.py",
        "ejemplo": "Resume un texto largo en pocas líneas"
    },
    "Expandir idea": {
        "archivo": "expandir_idea.py",
        "ejemplo": "Convierte una idea breve en un párrafo completo"
    },
    "Consultar Mnemosfera": {
        "archivo": "consultar_mnemosfera.py",
        "ejemplo": "Busca notas en tu bóveda de Obsidian por nombre"
    },
    "Búsqueda web": {
        "archivo": "buscar_web.py",
        "ejemplo": "Abre una búsqueda en YouTube o Google"
    },
    "Interlocutor socrático": {
        "archivo": "interlocutor_socratico.py",
        "ejemplo": "Conversa libremente con Polymatux sobre cualquier tema"
    },
    "Transcribir YouTube": {
        "archivo": "transcribir_youtube.py",
        "ejemplo": "Extrae y destila la transcripción de un video, guardándola en tu bóveda"
    },
    "Reproducir música": {
        "archivo": "reproducir_musica.py",
        "ejemplo": "Busca y reproduce música en YouTube Music"
    },
    "Diferenciador semántico": {
        "archivo": "diferenciador.py",
        "ejemplo": "Compara dos textos y explica sus diferencias de intención"
    },
    "Destilar artículo web": {
        "archivo": "destilar_articulo.py",
        "ejemplo": "Convierte un artículo web copiado en una nota destilada"
    },
}

def mostrar_ayuda():
    print("=" * 50)
    print("POLYMATUX, Sócrates de Silicio")
    print("Esto es lo que puedo hacer por ti:")
    print("=" * 50)

    for nombre, detalles in catalogo_funciones.items():
        print(f"\n📌 {nombre}")
        print(f"   {detalles['ejemplo']}")
        print(f"   (archivo: {detalles['archivo']})")

    print("\n" + "=" * 50)
    print(f"Total de funciones activas: {len(catalogo_funciones)}")

if __name__ == "__main__":
    mostrar_ayuda()
