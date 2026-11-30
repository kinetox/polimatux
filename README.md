# Polymatux — Sócrates de Silicio

Polymatux convierte artículos web y videos de YouTube en notas de conocimiento para Obsidian. También permite encontrar notas de Mnemosfera por título o palabra clave.

## Funciones

- **Destilar artículo web:** pega el texto y la URL en sus campos separados. Polymatux conserva la fuente y guarda la nota en la bóveda.
- **Destilar texto libre:** pega un fragmento, ensayo, apunte o transcripción sin URL. Guarda la nota con la estructura completa en Articulos-Web.
- **Transcribir video de YouTube:** pega la URL; Polymatux obtiene los subtítulos disponibles, crea una nota y la guarda en la bóveda.
- **Buscar en Mnemosfera:** busca el término en el nombre de las notas y en sus palabras clave YAML. Para notas antiguas, también lee el campo final **Ideas clave**. No realiza búsqueda semántica.

La ventana de escritorio presenta estas herramientas como acciones principales. Para destilar un artículo solicita por separado su enlace y el texto; así la nota conserva una fuente explícita y no depende del portapapeles.

Las notas siguen una estructura filosófica común, incluyen metadatos YAML y conservan URL, ideas clave y entidades al final. Los nombres únicos previenen sobrescribir notas ya existentes.

## Requisitos

- Windows 10 o 11
- Python 3.10 o superior
- Obsidian con la bóveda disponible localmente
- Google Drive para escritorio, si la bóveda se sincroniza con Drive
- Clave API de DeepSeek para crear y destilar notas

## Instalación

1. Clona este repositorio desde GitHub.
2. Abre PowerShell en la carpeta del proyecto.
3. Ejecuta:

   ```powershell
   python instalar_polymatux.py
   ```

4. En el selector, elige la raíz de Mnemosfera: la carpeta que contiene `.obsidian`.
5. El instalador prepara las carpetas de salida bajo `Oráculo Polymatux` y crea `config/config.yaml` local.
6. Añade tu clave de DeepSeek cuando el instalador la solicite. La clave se guarda únicamente en la configuración local, excluida de Git.

Para iniciar Polymatux manualmente desde la carpeta del proyecto:

```powershell
venv\Scripts\python.exe interfaz_polymatux.py
```

Al terminar, el instalador crea **Polymatux** en el menú Inicio y puede crear también un acceso directo en el escritorio. El acceso del menú apunta al entorno virtual y al icono de esa instalación.

El icono de Polymatux se incluye en el repositorio para que aparezca igual en las distintas laptops, tanto en la ventana como en el acceso directo.

## Carpetas de salida

Dentro de la bóveda seleccionada, Polymatux usa:

```text
Oráculo Polymatux/
├── Transcripciones-YouTube/
└── Articulos-Web/
```

En cada laptop se selecciona la raíz local de la misma bóveda sincronizada. Las rutas absolutas pueden variar entre equipos; las subcarpetas de destino se derivan de la bóveda seleccionada.

## Configuración local y GitHub

`config/config.yaml` contiene la ruta local de la bóveda y la clave API. Está excluido de Git. No compartas ese archivo ni subas claves API al repositorio.

Cada laptop necesita su propia instalación, configuración local y clave API. GitHub distribuye el código; Google Drive sincroniza las notas de la bóveda.
