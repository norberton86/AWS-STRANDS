"""Patrón Factory para instanciar el modelo de un agente Strands según el proveedor.

Uso:
    from model_factory import ModelFactory

    modelo = ModelFactory.create()                       # proveedor desde MODEL_PROVIDER (default: ollama)
    modelo = ModelFactory.create("gemini")               # proveedor explícito
    modelo = ModelFactory.create("openai", "gpt-4o")     # proveedor + modelo

Proveedores: ollama, ollama-cloud, gemini, openai, anthropic, bedrock.
Cada proveedor lee su configuración de variables de entorno (ver cada función).
"""

import os
from typing import Callable

from strands.models import Model

DEFAULT_PROVIDER = "ollama"


def _require_env(name: str, provider: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"Define la variable de entorno {name} para usar '{provider}'.")
    return value


# Cada creador importa su SDK dentro de la función: solo se necesita instalar
# el extra del proveedor que realmente se usa.
def _crear_ollama(model_id: str | None) -> Model:
    from strands.models.ollama import OllamaModel

    return OllamaModel(
        host=os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
        model_id=model_id or os.environ.get("OLLAMA_MODEL", "qwen3.5:9b"),
        # Permite al SDK calcular el % de uso del contexto (Offload / "auto")
        # context_window_limit=int(os.environ.get("OLLAMA_CONTEXT_WINDOW", "32768")),
    )


def _crear_ollama_cloud(model_id: str | None) -> Model:
    from strands.models.ollama import OllamaModel

    api_key = _require_env("OLLAMA_API_KEY", "ollama-cloud")
    return OllamaModel(
        host=os.environ.get("OLLAMA_CLOUD_HOST", "https://ollama.com"),
        ollama_client_args={"headers": {"Authorization": f"Bearer {api_key}"}},
        model_id=model_id or os.environ.get("OLLAMA_CLOUD_MODEL", "gpt-oss:120b"),
    )


def _crear_gemini(model_id: str | None) -> Model:
    from strands.models.gemini import GeminiModel

    return GeminiModel(
        client_args={"api_key": _require_env("GEMINI_API_KEY", "gemini")},
        model_id=model_id or os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
    )


def _crear_openai(model_id: str | None) -> Model:
    from strands.models.openai import OpenAIModel

    return OpenAIModel(
        client_args={"api_key": _require_env("OPENAI_API_KEY", "openai")},
        model_id=model_id or os.environ.get("OPENAI_MODEL", "gpt-4o"),
    )


def _crear_anthropic(model_id: str | None) -> Model:
    from strands.models.anthropic import AnthropicModel

    return AnthropicModel(
        client_args={"api_key": _require_env("ANTHROPIC_API_KEY", "anthropic")},
        model_id=model_id or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
    )


def _crear_bedrock(model_id: str | None) -> Model:
    from strands.models.bedrock import BedrockModel

    # Credenciales y región vía cadena estándar de AWS (AWS_PROFILE, AWS_REGION, ...)
    model_id = model_id or os.environ.get("BEDROCK_MODEL_ID")
    config = {"model_id": model_id} if model_id else {}  # sin id, Bedrock usa su modelo por defecto
    return BedrockModel(region_name=os.environ.get("AWS_REGION"), **config)


class ModelFactory:
    """Crea modelos de Strands a partir del nombre del proveedor."""

    _creadores: dict[str, Callable[[str | None], Model]] = {
        "ollama": _crear_ollama,
        "ollama-cloud": _crear_ollama_cloud,
        "gemini": _crear_gemini,
        "openai": _crear_openai,
        "anthropic": _crear_anthropic,
        "bedrock": _crear_bedrock,
    }

    @classmethod
    def register(cls, provider: str, creador: Callable[[str | None], Model]) -> None:
        """Registra un proveedor nuevo sin modificar la fábrica (abierto a extensión)."""
        cls._creadores[provider.lower()] = creador

    @classmethod
    def providers(cls) -> list[str]:
        return sorted(cls._creadores)

    @classmethod
    def create(cls, provider: str | None = None, model_id: str | None = None) -> Model:
        nombre = (provider or os.environ.get("MODEL_PROVIDER", DEFAULT_PROVIDER)).lower()
        creador = cls._creadores.get(nombre)
        if creador is None:
            raise ValueError(
                f"Proveedor '{nombre}' no soportado. Disponibles: {', '.join(cls.providers())}."
            )
        return creador(model_id)
