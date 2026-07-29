import webbrowser

def buscar_web(motor, consulta):
    consulta_formateada = consulta.replace(" ", "+")

    urls = {
        "youtube": f"https://www.youtube.com/results?search_query={consulta_formateada}",
        "google": f"https://www.google.com/search?q={consulta_formateada}",
    }

    url = urls.get(motor.lower(), urls["google"])
    webbrowser.open(url)
    print(f"Abriendo búsqueda de '{consulta}' en {motor}...")

# Prueba directa
if __name__ == "__main__":
    motor = input("¿Dónde quieres buscar? (youtube/google): ")
    consulta = input("¿Qué quieres buscar?: ")
    buscar_web(motor, consulta)