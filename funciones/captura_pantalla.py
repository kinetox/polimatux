import pyautogui
import os
import time
from datetime import datetime

def tomar_captura(carpeta_destino="capturas_polymatux", delay=5):
    """
    Toma una captura de pantalla con una cuenta regresiva previa.
    
    Args:
        carpeta_destino: Carpeta donde guardar la captura.
        delay: Segundos de espera antes de tomar la captura (default 5).
               El usuario puede pasar delay=0 para captura instantanea.
    """
    if not os.path.exists(carpeta_destino):
        os.makedirs(carpeta_destino)

    if delay > 0:
        print(f"Preparando captura en {delay} segundos...")
        print("Minimiza Polymatux o cambia a la ventana que quieras capturar.")
        for i in range(delay, 0, -1):
            print(f"  {i}...")
            time.sleep(1)
        print("¡Capturando!")
    else:
        print("Tomando captura instantanea...")

    fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre_archivo = f"captura_{fecha}.png"
    ruta_completa = os.path.join(carpeta_destino, nombre_archivo)

    captura = pyautogui.screenshot()
    captura.save(ruta_completa)

    print(f"Captura guardada en: {ruta_completa}")
    return ruta_completa

# Prueba directa
if __name__ == "__main__":
    tomar_captura(delay=3)
