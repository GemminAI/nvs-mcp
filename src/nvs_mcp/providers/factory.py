"""ProviderFactory — Dependency Injection for LayerProvider instances.

Callers must never `new` providers directly; resolve via this factory.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from nvs_mcp.providers.base import LayerProvider
from nvs_mcp.providers.claude_provider import ClaudeProvider
from nvs_mcp.providers.gemini_provider import GeminiProvider
from nvs_mcp.providers.local_provider import LocalProvider
from nvs_mcp.providers.mock import MockProvider
from nvs_mcp.providers.openai_provider import OpenAIProvider

ProviderBuilder = Callable[[], LayerProvider]


class ProviderFactory:
    """DI container mapping implementation keys → provider builders/instances."""

    def __init__(self) -> None:
        self._builders: dict[str, ProviderBuilder] = {}
        self._singletons: dict[str, LayerProvider] = {}

    def register(self, key: str, builder: ProviderBuilder, *, singleton: bool = True) -> None:
        self._builders[key] = builder
        if not singleton and key in self._singletons:
            del self._singletons[key]

    def get(self, implementation: str) -> LayerProvider:
        if implementation in self._singletons:
            return self._singletons[implementation]
        try:
            builder = self._builders[implementation]
        except KeyError as exc:
            raise KeyError(f"unknown provider implementation: {implementation}") from exc
        instance = builder()
        self._singletons[implementation] = instance
        return instance

    def list_implementations(self) -> list[str]:
        return sorted(self._builders)


def build_default_provider_factory(**overrides: Any) -> ProviderFactory:
    """Wire default providers. Overrides may inject prebuilt instances for tests."""

    factory = ProviderFactory()
    factory.register("mock", lambda: MockProvider())
    factory.register("openai", lambda: OpenAIProvider())
    factory.register("claude", lambda: ClaudeProvider())
    factory.register("gemini", lambda: GeminiProvider())
    factory.register("local", lambda: LocalProvider())
    # Alias keys used in PortObject.provider.implementation
    factory.register("openai_gpt4o_adapter", lambda: factory.get("openai"))
    factory.register("claude_adapter", lambda: factory.get("claude"))
    factory.register("gemini_adapter", lambda: factory.get("gemini"))
    factory.register("local_adapter", lambda: factory.get("local"))
    factory.register("mock_adapter", lambda: factory.get("mock"))

    for key, value in overrides.items():
        if isinstance(value, LayerProvider):
            factory.register(key, lambda v=value: v)
        elif callable(value):
            factory.register(key, value)
    return factory
