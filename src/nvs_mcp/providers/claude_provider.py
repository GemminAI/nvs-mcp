"""ClaudeProvider — L2 semantic annotator via Anthropic Messages API."""

from __future__ import annotations

import os
from typing import Any

import httpx

from nvs_mcp.ports.models import PortObject
from nvs_mcp.providers.base import LayerProvider


class ClaudeProvider(LayerProvider):
    name = "claude"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        self.base_url = (
            base_url or os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
        ).rstrip("/")

    async def invoke(self, payload: dict[str, Any], port: PortObject) -> dict[str, Any]:
        raw = payload.get("raw_data") or payload.get("text") or str(payload)
        if not self.api_key:
            return {
                "type": port.output.type,
                "features": {
                    "summary": f"[claude-offline] {str(raw)[:200]}",
                    "confidence": 0.4,
                    "mode": "offline_stub",
                },
                "provider": self.name,
            }

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        body = {
            "model": self.model,
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": str(raw)}],
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{self.base_url}/v1/messages", headers=headers, json=body)
            resp.raise_for_status()
            data = resp.json()
        parts = data.get("content") or []
        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return {
            "type": port.output.type,
            "features": {"summary": text, "confidence": 0.85, "model": self.model},
            "provider": self.name,
        }
