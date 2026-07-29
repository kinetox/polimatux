"""
Script puente para ejecutar dictado_rapido desde una terminal separada.
Este script es ultra-simple para evitar errores de importación.
"""
import sys
import os
import time
import json
import tempfile
import traceback

ARCHIVO_RESULTADO = os.path.join(tempfile.gettempdir(), "polymatux_dictado_resultado.json")
ARCHIVO_ERROR = os.path.join(tempfile.gettempdir(), "polymatux_dictado_error.json")

def main():
    # 1. Cambiar al directorio del proyecto
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    
    # 2. Importar y ejecutar dictado_rapido
    from funciones.dictado_rapido import dictado_rapido
    resultado = dictado_rapido()
    
    if resultado:
        print(f"\n✅ Texto transcrito: {resultado}")
    else:
        print("\n⚠️ No se obtuvo texto.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_msg = f"Error: {e}\n{traceback.format_exc()}"
        print(f"❌ {error_msg}")
        try:
            with open(ARCHIVO_ERROR, "w", encoding="utf-8") as f:
                json.dump({"error": error_msg, "timestamp": time.time()}, f)
        except:
            pass
    
    # Pausa final
    print("\nPresiona Enter para cerrar...")
    try:
        sys.stdin = open(0, 'r')  # Reabrir stdin
        input()
    except:
        try:
            time.sleep(10)
        except:
            pass
