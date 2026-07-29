import shutil
import os
from datetime import datetime


def hacer_respaldo(carpeta_origen, carpeta_destino):
    """
    Hace una copia de seguridad completa de una carpeta.

    Args:
        carpeta_origen: Ruta de la carpeta a respaldar.
        carpeta_destino: Ruta donde se guardará el respaldo (carpeta padre).

    Returns:
        str: Mensaje de éxito o error.
    """
    # Validar que la carpeta origen exista
    if not os.path.exists(carpeta_origen):
        return f"Error: la carpeta origen '{carpeta_origen}' no existe."

    # Validar que la carpeta destino exista
    if not os.path.exists(carpeta_destino):
        return f"Error: la carpeta destino '{carpeta_destino}' no existe."

    try:
        nombre_carpeta = os.path.basename(carpeta_origen.rstrip("\\/"))
        fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nombre_respaldo = f"{nombre_carpeta}_respaldo_{fecha}"
        ruta_completa_destino = os.path.join(carpeta_destino, nombre_respaldo)

        print(f"📦 Copiando '{carpeta_origen}' → '{ruta_completa_destino}' ...")
        shutil.copytree(carpeta_origen, ruta_completa_destino, dirs_exist_ok=False)
        return f"✅ Respaldo completado en: {ruta_completa_destino}"

    except FileExistsError:
        return f"Error: ya existe un respaldo con ese nombre en '{carpeta_destino}'."
    except PermissionError:
        return f"Error: no tienes permisos para acceder a '{carpeta_origen}' o '{carpeta_destino}'."
    except Exception as e:
        return f"Error inesperado durante el respaldo: {e}"


# Prueba directa
if __name__ == "__main__":
    origen = input("Ruta de la carpeta a respaldar: ").strip()
    destino = input("Ruta donde guardar el respaldo: ").strip()
    resultado = hacer_respaldo(origen, destino)
    print(resultado)
