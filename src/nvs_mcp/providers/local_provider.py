"""LocalProvider — heuristic / local SLM-shaped L2 annotator (no external API)."""

from __future__ import annotations

import hashlib
from typing import Any

from nvs_mcp.ports.models import PortObject
from nvs_mcp.providers.base import LayerProvider


class LocalProvider(LayerProvider):
    name = "local"

    async def invoke(self, payload: dict[str, Any], port: PortObject) -> dict[str, Any]:
        raw = str(payload.get("raw_data") or payload.get("text") or payload)
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
        words = [w for w in raw.lower().split() if w.isalpha()]
        return {
            "type": port.output.type,
            "features": {
                "summary": raw[:240],
                "keywords": sorted(set(words))[:16],
                "fingerprint": digest,
                "confidence": 0.7,
                "mode": "local_heuristic",
            },
            "provider": self.name,
        }
