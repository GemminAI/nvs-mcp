"""GeminiProvider — L2 semantic annotator via Google Generative Language API."""

from __future__ import annotations

import os
from typing import Any

import httpx

from nvs_mcp.ports.models import PortObject
from nvs_mcp.providers.base import LayerProvider


class GeminiProvider(LayerProvider):
    name = "gemini"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        self.base_url = (
            base_url
            or os.getenv(
                "GEMINI_BASE_URL",
                "https://generativelanguage.googleapis.com/v1beta",
            )
        ).rstrip("/")

    async def invoke(self, payload: dict[str, Any], port: PortObject) -> dict[str, Any]:
        raw = payload.get("raw_data") or payload.get("text") or str(payload)
        if not self.api_key:
            return {
                "type": port.output.type,
                "features": {
                    "summary": f"[gemini-offline] {str(raw)[:200]}",
                    "confidence": 0.4,
                    "mode": "offline_stub",
                },
                "provider": self.name,
            }

        url = f"{self.base_url}/models/{self.model}:generateContent"
        params = {"key": self.api_key}
        body = {"contents": [{"parts": [{"text": str(raw)}]}]}
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(url, params=params, json=body)
            resp.raise_for_status()
            data = resp.json()
        candidates = data.get("candidates") or []
        text = ""
        if candidates:
            parts = candidates[0].get("content", {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return {
            "type": port.output.type,
            "features": {"summary": text, "confidence": 0.85, "model": self.model},
            "provider": self.name,
        }
