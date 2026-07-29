"""
Módulo central para crear clientes de LLM.
Soporta DeepSeek (API) y Ollama (local) con detección automática.

Flujo:
1. Intenta usar Ollama local (modelo rápido/preciso según la función)
2. Si Ollama no está disponible o no tiene el modelo, cae a DeepSeek API
3. Las funciones complejas (transcripciones, diálogos) siempre usan DeepSeek
"""

import yaml
import requests
from openai import OpenAI


def _cargar_config():
    """Carga la configuración desde config/config.yaml"""
    with open("config/config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _modelos_ollama_disponibles():
    """
    Consulta la API de Ollama para ver qué modelos están instalados.
    Retorna una lista de nombres de modelos, o lista vacía si Ollama no responde.
    """
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        if r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
    except (requests.ConnectionError, requests.Timeout):
        pass  # Ollama no está corriendo
    return []


def _intentar_ollama(modelo_deseado):
    """
    Intenta crear un cliente de Ollama con el modelo especificado.
    Si el modelo no está disponible o Ollama no responde, retorna (None, None).
    """
    modelos = _modelos_ollama_disponibles()
    if not modelos:
        return None, None

    # Buscar el modelo deseado (puede tener sufijos como :latest)
    for m in modelos:
        if m.startswith(modelo_deseado):
            return OpenAI(
                api_key="ollama",
                base_url="http://localhost:11434/v1"
            ), m  # Usar el nombre exacto que reporta Ollama

    return None, None


def crear_cliente_rapido():
    """
    Cliente para tareas básicas (corregir, resumir).
    Prioriza Ollama local (qwen2.5:3b). Si no está disponible, usa DeepSeek API.
    """
    cliente, modelo = _intentar_ollama("qwen2.5:3b")
    if cliente:
        return cliente, modelo
    # Fallback a DeepSeek
    return crear_cliente_deepseek()


def crear_cliente_preciso():
    """
    Cliente para tareas que requieren más calidad (traducir, expandir, comparar).
    Prioriza Ollama local (qwen2.5:3b). Si no está disponible, usa DeepSeek API.
    """
    cliente, modelo = _intentar_ollama("qwen2.5:3b")
    if cliente:
        return cliente, modelo
    # Fallback a DeepSeek
    return crear_cliente_deepseek()


def crear_cliente_deepseek():
    """
    Cliente para tareas complejas (destilar, transcribir, conversaciones).
    Siempre usa DeepSeek API. No tiene fallback.
    """
    config = _cargar_config()
    return OpenAI(
        api_key=config["apis"]["deepseek_key"],
        base_url="https://api.deepseek.com"
    ), "deepseek-chat"
