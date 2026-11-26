# 🧠 Polymatux — Sócrates de Silicio

Asistente personal inteligente con interfaz gráfica, diseñado para integrarse con **Obsidian (Mnemosfera)**, Google Drive y múltiples herramientas de productividad.

## ✨ Funcionalidades principales

| Categoría | Funciones |
|-----------|-----------|
| **Texto** | Corrección, traducción, resumen, expansión de ideas, destilado de artículos |
| **Búsqueda** | Web (Google/YouTube), búsqueda de notas por nombre en Mnemosfera |
| **Multimedia** | Reproducción de música, transcripción de YouTube |
| **Análisis** | Comparación de textos, interlocutor socrático |

## 📋 Requisitos

- **Python 3.10** o superior
- **Google Drive Desktop** sincronizando la carpeta local de tu bóveda Obsidian
- **DeepSeek API key** (para funciones de IA)
- **Ollama** (opcional) — para usar modelos locales en lugar de DeepSeek

## 🚀 Instalación rápida

```bash
# 1. Clonar el repositorio
git clone https://github.com/kinetox/polimatux.git
cd polimatux

# 2. Ejecutar el instalador automático
python instalar_polymatux.py
```

El instalador hará todo automáticamente:

1. ✅ Crear el entorno virtual e instalar dependencias
2. ✅ Elegir y validar la carpeta local de tu bóveda de Obsidian
3. ✅ Mostrar las carpetas de destino y generar la configuración local
4. ✅ Instalar acceso directo en el escritorio (opcional)

## 🔧 Instalación manual

Si prefieres hacerlo paso a paso:

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar el entorno
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar rutas y API key
cp config\config.yaml.example config\config.yaml
# Edita config/config.yaml con tus rutas y API key

# 5. Iniciar Polymatux
python interfaz_polymatux.py
```

La configuración (`config/config.yaml`) se crea en cada laptop y no se comparte
por GitHub: cada equipo puede tener una ruta local de Google Drive distinta. La
clave de DeepSeek tampoco debe subirse al repositorio. En las demás laptops,
clona el repositorio, ejecuta el instalador y selecciona allí la bóveda ya
sincronizada por Google Drive. Las notas sí se sincronizan dentro de la bóveda.

## 📁 Carpetas de destino en la bóveda

```
Mi unidad de Google Drive/
└── Mnemosfera/
    └── Mnemosfera/                    ← Bóveda Obsidian
        ├── Oráculo Polymatux/
        │   ├── Transcripciones-YouTube/
        │   └── Articulos-Web/
        ├── 1. Panóptico Mnemosférico/
        ├── Mnemoverso Episteme/
        └── ...

```

> **Nota:** Las carpetas se sincronizan automáticamente entre dispositivos vía Google Drive.

## ⚙️ Configuración

El archivo `config/config.yaml` contiene toda la configuración:

```yaml
rutas:
  boveda_obsidian: "RUTA_A_TU_BOVEDA"           # Bóveda de Obsidian
  carpeta_transcripciones: "RUTA_TRANSCRIPCIONES" # Transcripciones de YouTube
  carpeta_articulos: "RUTA_ARTICULOS"            # Artículos destilados

apis:
  deepseek_key: "TU_CLAVE_AQUI"                  # API key de DeepSeek
```

## 🧪 Tests

```bash
python -m pytest tests/ -v
```

## 📦 Dependencias principales

- **PyQt6** — Interfaz gráfica
- **OpenAI** — Cliente DeepSeek API
- **YouTube Transcript API** — Obtención de subtítulos de videos
- **Pyperclip** — Captura de texto desde el portapapeles

## 🔒 Privacidad

- Las API keys se almacenan localmente en `config/config.yaml`
- Los datos personales (notas, transcripciones) permanecen en tu Google Drive
- El repositorio es **privado** — solo tú tienes acceso

## 📝 Licencia

Uso personal. Todos los derechos reservados.
