"""OpenAI-compatible live model integration."""

from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any

from structured_output_agent.model import ModelAdapter, OpenAICompatibleAdapter


class _JSONModeCompletions:
    """Add conservative local-inference defaults around the sibling adapter."""

    def __init__(self, completions: Any) -> None:
        self._completions = completions

    def create(self, **kwargs: Any) -> Any:
        kwargs.setdefault("temperature", 0)
        kwargs.setdefault("response_format", {"type": "json_object"})
        return self._completions.create(**kwargs)


@dataclass(frozen=True)
class LiveModelConfig:
    """Connection settings supplied by the application, never embedded in code."""

    base_url: str
    model: str | None = None
    api_key: str = "local"
    json_mode: bool = True

    def __post_init__(self) -> None:
        if not self.base_url.strip():
            raise ValueError("base_url must not be empty")
        if self.model is not None and not self.model.strip():
            raise ValueError("model must not be empty when supplied")


class LiveModel:
    """Resolve a model and expose the sibling's validated adapter boundary."""

    def __init__(self, config: LiveModelConfig) -> None:
        self.config = config
        self.client = _openai_client(config)
        model = config.model or self._first_model()
        if not model:
            raise RuntimeError("The configured model endpoint returned no models.")
        self.model = model

        completions = self.client.chat.completions
        if config.json_mode:
            completions = _JSONModeCompletions(completions)
        client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
        self.adapter: ModelAdapter = OpenAICompatibleAdapter(client, model)

    def _first_model(self) -> str | None:
        models = self.client.models.list().data
        return str(models[0].id) if models else None


def _openai_client(config: LiveModelConfig) -> Any:
    try:
        from openai import OpenAI
    except ImportError as error:  # pragma: no cover - packaging guard
        raise RuntimeError(
            "Install the project dependencies to use the OpenAI-compatible client."
        ) from error
    return OpenAI(
        base_url=config.base_url.rstrip("/"),
        api_key=config.api_key or "local",
    )


def list_models(config: LiveModelConfig) -> list[str]:
    """Return model IDs from the configured OpenAI-compatible endpoint."""

    client = _openai_client(config)
    return [str(item.id) for item in client.models.list().data]
