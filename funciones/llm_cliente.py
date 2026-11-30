"""Cliente de DeepSeek utilizado para crear notas de Obsidian."""

import yaml
from openai import OpenAI


def _cargar_config():
    """Carga la configuración local del proyecto."""
    with open("config/config.yaml", "r", encoding="utf-8") as archivo:
        return yaml.safe_load(archivo)


def crear_cliente_deepseek():
    """Crea un cliente compatible con la API de DeepSeek."""
    config = _cargar_config()
    api_key = config.get("apis", {}).get("deepseek_key")
    if not api_key or api_key == "TU_CLAVE_AQUI":
        raise ValueError("Configura tu clave API de DeepSeek en config/config.yaml.")
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com"), "deepseek-chat"
