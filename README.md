# 🧠 Polymatux — Sócrates de Silicio

Asistente personal inteligente con interfaz gráfica, diseñado para integrarse con **Obsidian (Mnemosfera)**, Google Drive y múltiples herramientas de productividad.

## ✨ Funcionalidades principales

| Categoría | Funciones |
|-----------|-----------|
| **Texto** | Corrección, traducción, resumen, expansión de ideas, destilado de artículos |
| **Búsqueda** | Web (Google/YouTube), búsqueda semántica en Mnemosfera y material externo |
| **Voz** | Texto a voz, dictado directo, notas de voz estructuradas, conversación por voz |
| **Multimedia** | OCR en imágenes, reproducción de música, transcripción de YouTube |
| **Sistema** | Apertura de aplicaciones, gestión de energía, respaldo de carpetas, portapapeles |
| **Análisis** | Comparación de textos, interlocutor socrático, minutas de reuniones |

## 📋 Requisitos

- **Python 3.10** o superior
- **Google Drive Desktop** sincronizado con las cuentas:
  - `jorge3153047675@gmail.com` → Mnemosfera (bóveda Obsidian)
  - `kinetox.libros@gmail.com` → Biblioteca EPUB (opcional)
- **DeepSeek API key** (para funciones de IA)
- **Ollama** (opcional) — para usar modelos locales en lugar de DeepSeek

## 🚀 Instalación rápida

```bash
# 1. Clonar el repositorio
git clone https://github.com/TU_USUARIO/Polymatux.git
cd Polymatux

# 2. Ejecutar el instalador automático
python instalar_polymatux.py
```

El instalador hará todo automáticamente:

1. ✅ Crear el entorno virtual e instalar dependencias
2. ✅ Detectar tu bóveda de Obsidian en Google Drive
3. ✅ Detectar tu biblioteca EPUB en Google Drive
4. ✅ Generar `config/config.yaml` con las rutas correctas
5. ✅ Crear carpetas locales necesarias
6. ✅ Instalar acceso directo en el escritorio (opcional)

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

## 📁 Estructura de carpetas en Drive

```
Mi unidad (jorge3153047675@gmail.com)/
└── Mnemosfera/
    └── Mnemosfera/                    ← Bóveda Obsidian
        ├── Oráculo Polymatux/
        │   ├── Transcripciones-YouTube/
        │   └── Articulos-Web/
        ├── 1. Panóptico Mnemosférico/
        ├── Mnemoverso Episteme/
        └── ...

Mi unidad (kinetox.libros@gmail.com)/
└── Biblioteca Calibre/               ← Libros EPUB
```

> **Nota:** Las carpetas se sincronizan automáticamente entre dispositivos vía Google Drive.

## ⚙️ Configuración

El archivo `config/config.yaml` contiene toda la configuración:

```yaml
rutas:
  boveda_obsidian: "RUTA_A_TU_BOVEDA"           # Bóveda de Obsidian
  carpeta_transcripciones: "RUTA_TRANSCRIPCIONES" # Transcripciones de YouTube
  carpeta_articulos: "RUTA_ARTICULOS"            # Artículos destilados
  carpeta_biblioteca_epub: "RUTA_EPUB"           # Biblioteca Calibre
  carpeta_minutas: "minutas_generadas"           # Minutas PDF (local)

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
- **LanceDB + Sentence-Transformers** — Búsqueda semántica
- **Faster-Whisper** — Transcripción de voz
- **Piper TTS** — Síntesis de voz
- **EbookLib + BeautifulSoup** — Procesamiento de EPUB
- **ReportLab** — Generación de PDFs

## 🔒 Privacidad

- Las API keys se almacenan localmente en `config/config.yaml`
- Los datos personales (notas, transcripciones) permanecen en tu Google Drive
- El repositorio es **privado** — solo tú tienes acceso

## 📝 Licencia

Uso personal. Todos los derechos reservados.
