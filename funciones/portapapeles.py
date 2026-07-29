import pyperclip
import time
import sqlite3
from datetime import datetime

# Crear la base de datos si no existe
conexion = sqlite3.connect("historial_portapapeles.db")
cursor = conexion.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS historial (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contenido TEXT,
    fecha TEXT
)
""")
conexion.commit()

def guardar_en_historial(texto):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO historial (contenido, fecha) VALUES (?, ?)", (texto, fecha))
    conexion.commit()

def escuchar_portapapeles():
    print("Escuchando el portapapeles... Copia algo para probar (Ctrl+C en cualquier lugar).")
    print("Presiona Ctrl+C aquí en la terminal para detener el programa.\n")

    ultimo_contenido = ""
    try:
        while True:
            contenido_actual = pyperclip.paste()
            if contenido_actual != ultimo_contenido and contenido_actual.strip() != "":
                # Mostrar preview de lo copiado
                preview = contenido_actual[:80].replace("\n", " ")
                if len(contenido_actual) > 80:
                    preview += "..."
                print(f"✅ Copiado ({len(contenido_actual)} chars): {preview}")
                guardar_en_historial(contenido_actual)
                ultimo_contenido = contenido_actual
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nDeteniendo el escucha de portapapeles.")

def mostrar_historial():
    cursor.execute("SELECT contenido, fecha FROM historial ORDER BY id DESC LIMIT 10")
    resultados = cursor.fetchall()
    print("\n" + "=" * 60)
    print("   📋 ÚLTIMOS 10 ELEMENTOS COPIADOS")
    print("=" * 60)
    for i, (contenido, fecha) in enumerate(resultados, 1):
        print(f"\n─── #{i} — {fecha} ───")
        print(contenido)
        print("─" * 40)
    print(f"\nTotal de elementos guardados: {len(resultados)}")
    print("=" * 60)

if __name__ == "__main__":
    opcion = input("¿Quieres (1) escuchar el portapapeles o (2) ver el historial guardado?: ")
    if opcion == "1":
        escuchar_portapapeles()
    else:
        mostrar_historial()