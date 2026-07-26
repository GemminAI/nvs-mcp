"""OpenAIProvider — L2 semantic annotator via OpenAI-compatible API."""

from __future__ import annotations

import os
from typing import Any

import httpx

from nvs_mcp.ports.models import PortObject
from nvs_mcp.providers.base import LayerProvider


class OpenAIProvider(LayerProvider):
    name = "openai"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip(
            "/"
        )

    async def invoke(self, payload: dict[str, Any], port: PortObject) -> dict[str, Any]:
        raw = payload.get("raw_data") or payload.get("text") or str(payload)
        if not self.api_key:
            return {
                "type": port.output.type,
                "features": {
                    "summary": f"[openai-offline] {str(raw)[:200]}",
                    "confidence": 0.4,
                    "mode": "offline_stub",
                },
                "provider": self.name,
            }

        headers = {"Authorization": f"Bearer {self.api_key}"}
        body = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Extract semantic features as a short JSON-friendly summary.",
                },
                {"role": "user", "content": str(raw)},
            ],
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{self.base_url}/chat/completions", headers=headers, json=body)
            resp.raise_for_status()
            data = resp.json()
        text = data["choices"][0]["message"]["content"]
        return {
            "type": port.output.type,
            "features": {"summary": text, "confidence": 0.85, "model": self.model},
            "provider": self.name,
        }
