# crear_registro_automatico.py
import os
import importlib.util
import sys

def analizar_funciones():
    """
    Analiza automáticamente todas las funciones en la carpeta funciones/
    y genera un registro básico
    """
    sys.path.append("funciones")
    
    # Lista de funciones que NO necesitan entrada (las que son automáticas)
    funciones_automaticas = [
        'gestion_energia',
        'portapapeles',
        'captura_pantalla',
        'escuchar',
        'verificar_microfono',
        'hablar'
    ]
    
    # Lista de funciones que SÍ necesitan entrada
    funciones_con_entrada = {
        'corregir_texto': ('corregir', '📝 Ingresa el texto a corregir:'),
        'traducir': ('traducir', '🌐 Ingresa el texto a traducir:'),
        'resumir': ('resumir', '📄 Pega el texto a resumir:'),
        'expandir_idea': ('expandir', '💡 Escribe la idea a expandir:'),
        'diferenciador': ('comparar_textos', '📊 Pega dos textos separados por |||:'),
        'buscar_web': ('buscar', '🔍 Ingresa tu búsqueda:'),
        'interlocutor_socratico': ('interlocutor', '💬 ¿Qué quieres preguntar?'),
        'consultar_mnemosfera': ('consultar', '🧠 Ingresa tu consulta:'),
        'busqueda_semantica': ('buscar_semantico', '🔎 Ingresa tu búsqueda semántica:'),
        'extraer_texto_imagen': ('extraer', '🖼️ Ingresa la ruta de la imagen:'),
        'minuta_reunion': ('generar_minuta', '📋 Pega la transcripción de la reunión:'),
        'leer_en_voz': ('leer', '📖 Ingresa el texto a leer:'),
        'dictado_directo': ('dictar', '🎤 Comienza a dictar...'),
        'reproducir_musica': ('reproducir', '🎵 Ingresa el nombre de la canción:'),
        'biblioteca_epub': ('gestionar_epub', '📚 Ruta del archivo EPUB:'),
        'transcribir_youtube': ('transcribir', '🎬 Ingresa la URL de YouTube:'),
        'respaldo': ('respaldar', '💾 Ruta a respaldar:'),
        'nota_de_voz': ('nota_voz', '🎙️ Graba nota de voz...'),
    }
    
    print("""
    ============================================================
    🏛️  GENERANDO REGISTRO DE FUNCIONES DE POLYMATUX
    ============================================================
    """)
    
    # Generar el código del registro
    codigo_registro = """import sys
sys.path.append("funciones")

# === IMPORTACIONES DE TODAS LAS FUNCIONES ===
"""
    
    # Agregar imports
    for archivo in os.listdir('funciones'):
        if archivo.endswith('.py') and archivo != '__init__.py':
            nombre_modulo = archivo[:-3]
            if nombre_modulo in funciones_con_entrada or nombre_modulo in funciones_automaticas:
                codigo_registro += f"from {nombre_modulo} import *\n"
    
    codigo_registro += """
    
# === CATÁLOGO DE FUNCIONES ===
CATALOGO = {
"""
    
    # Agregar funciones automáticas
    for nombre_funcion in funciones_automaticas:
        if os.path.exists(f'funciones/{nombre_funcion}.py'):
            nombre_archivo = nombre_funcion
            # Intentar descubrir el nombre exacto de la función
            try:
                spec = importlib.util.spec_from_file_location(
                    nombre_funcion, 
                    f'funciones/{nombre_funcion}.py'
                )
                modulo = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(modulo)
                
                # Buscar la primera función en el módulo
                nombre_funcion_real = nombre_funcion
                for item in dir(modulo):
                    if not item.startswith('_') and callable(getattr(modulo, item)):
                        nombre_funcion_real = item
                        break
                        
                # Etiqueta bonita
                etiqueta_bonita = nombre_funcion.replace('_', ' ').title()
                codigo_registro += f'''
    "{etiqueta_bonita}": {{
        "funcion": {nombre_funcion_real},
        "necesita_entrada": False,
        "etiqueta_entrada": "",
        "descripcion": "{etiqueta_bonita}"
    }},
'''
            except:
                pass
    
    # Agregar funciones con entrada
    for nombre_funcion, (funcion_especifica, etiqueta) in funciones_con_entrada.items():
        if os.path.exists(f'funciones/{nombre_funcion}.py'):
            etiqueta_bonita = nombre_funcion.replace('_', ' ').title()
            codigo_registro += f'''
    "{etiqueta_bonita}": {{
        "funcion": {funcion_especifica},
        "necesita_entrada": True,
        "etiqueta_entrada": "{etiqueta}",
        "descripcion": "{etiqueta_bonita}"
    }},
'''
    
    codigo_registro += """
}
"""
    
    # Guardar el archivo
    with open('registro_funciones_completo.py', 'w', encoding='utf-8') as f:
        f.write(codigo_registro)
    
    print("""
    ✅ ¡REGISTRO COMPLETO GENERADO!
    📁 Archivo: registro_funciones_completo.py
    
    🔧 PRÓXIMOS PASOS:
    1. Revisa el archivo generado
    2. Reemplaza tu registro_funciones.py con este
    3. Ejecuta la interfaz: python interfaz_polymatux.py
    """)

if __name__ == "__main__":
    analizar_funciones()