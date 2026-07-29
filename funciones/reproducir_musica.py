import webbrowser

def reproducir_youtube_music(consulta):
    consulta_formateada = consulta.replace(" ", "+")
    url = f"https://music.youtube.com/search?q={consulta_formateada}"
    webbrowser.open(url)
    print(f"Buscando '{consulta}' en YouTube Music...")

# Prueba directa
if __name__ == "__main__":
    consulta = input("¿Qué quieres escuchar?: ")
    reproducir_youtube_music(consulta)