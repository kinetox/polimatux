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
    "Respaldo de carpetas": {
        "archivo": "respaldo.py",
        "ejemplo": "Hace una copia de seguridad de una carpeta"
    },
    "Gestión de energía": {
        "archivo": "gestion_energia.py",
        "ejemplo": "Cambia el plan de energía de Windows (ahorro/equilibrado/rendimiento)"
    },
    "Captura de pantalla": {
        "archivo": "captura_pantalla.py",
        "ejemplo": "Toma una captura y la guarda organizada por fecha"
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
    "Portapapeles enriquecido": {
        "archivo": "portapapeles.py",
        "ejemplo": "Guarda un historial de todo lo que copias"
    },
    "Reproducir música": {
        "archivo": "reproducir_musica.py",
        "ejemplo": "Busca y reproduce música en YouTube Music"
    },
    "Abrir aplicaciones": {
        "archivo": "abrir_aplicacion.py",
        "ejemplo": "Abre programas conocidos (calculadora, bloc de notas, etc.)"
    },
    "Leer en voz alta": {
        "archivo": "leer_en_voz.py",
        "ejemplo": "Lee en voz alta el texto que tengas copiado"
    },
    "Diferenciador semántico": {
        "archivo": "diferenciador.py",
        "ejemplo": "Compara dos textos y explica sus diferencias de intención"
    },
    "Extraer texto de imagen (OCR)": {
        "archivo": "extraer_texto_imagen.py",
        "ejemplo": "Lee el texto contenido en una imagen"
    },
    "Conversación completa por voz": {
        "archivo": "polymatux_voz_completa.py",
        "ejemplo": "Habla con Polymatux usando tu voz, y él te responde con la suya"
    },
    "Dictado directo": {
        "archivo": "dictado_directo.py",
        "ejemplo": "Dicta y el texto aparece donde tengas el cursor"
    },
    "Destilar artículo web": {
        "archivo": "destilar_articulo.py",
        "ejemplo": "Convierte un artículo web copiado en una nota destilada"
    },
    "Nota de voz estructurada": {
        "archivo": "nota_de_voz.py",
        "ejemplo": "Dicta una reflexión y se guarda estructurada en tu Mnemosfera"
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