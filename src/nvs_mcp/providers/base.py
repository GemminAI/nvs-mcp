"""Provider interface — all L2 (and other) providers share this contract."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from nvs_mcp.ports.models import PortObject


class LayerProvider(ABC):
    """Uniform provider interface. Instances are obtained via ProviderFactory (DI)."""

    name: str

    @abstractmethod
    async def invoke(self, payload: dict[str, Any], port: PortObject) -> dict[str, Any]:
        """Execute the port's work and return a layer-compatible output object."""

    async def health(self) -> dict[str, Any]:
        return {"provider": self.name, "healthy": True}
