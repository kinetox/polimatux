"""Ayuda breve sobre las funciones de Obsidian disponibles en Polymatux."""

CATALOGO_FUNCIONES = {
    "Destilar artículo web": "Convierte el texto copiado de un artículo en una nota filosófica para la bóveda.",
    "Consultar Mnemosfera (por nombre)": "Busca notas de Obsidian por el nombre del archivo.",
    "Transcribir video de YouTube": "Extrae y destila la transcripción en una nota de Obsidian.",
}


def mostrar_ayuda():
    print("Polymatux — Sócrates de Silicio")
    print("Funciones conectadas con Obsidian:\n")
    for nombre, descripcion in CATALOGO_FUNCIONES.items():
        print(f"• {nombre}: {descripcion}")


if __name__ == "__main__":
    mostrar_ayuda()
