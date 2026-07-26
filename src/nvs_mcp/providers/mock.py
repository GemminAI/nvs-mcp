"""MockProvider — deterministic L2 semantic feature extraction for tests."""

from __future__ import annotations

from typing import Any

from nvs_mcp.ports.models import PortObject
from nvs_mcp.providers.base import LayerProvider


class MockProvider(LayerProvider):
    name = "mock"

    async def invoke(self, payload: dict[str, Any], port: PortObject) -> dict[str, Any]:
        raw = payload.get("raw_data") or payload.get("text") or str(payload)
        tokens = [t for t in str(raw).lower().replace(",", " ").split() if t]
        return {
            "type": port.output.type,
            "features": {
                "tokens": tokens[:32],
                "token_count": len(tokens),
                "confidence": 0.91,
                "summary": f"mock-annotated:{str(raw)[:120]}",
            },
            "source_payload_type": payload.get("type", "unknown"),
            "provider": self.name,
        }
