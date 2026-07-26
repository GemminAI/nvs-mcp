"""ObservationAdapter — delegates L1 observation construction to Observation Runtime / HEXT."""

from __future__ import annotations

import os
from typing import Any

import httpx

from nvs_mcp.adapters.hext_adapter import HEXTAdapter


class ObservationAdapter:
    """Adapter to SensOS Observation Runtime (:8090) with HEXT fallback."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        hext: HEXTAdapter | None = None,
    ) -> None:
        self.base_url = (
            base_url
            or os.getenv("OBSERVATION_RUNTIME_URL")
            or "http://127.0.0.1:8090"
        ).rstrip("/")
        self._hext = hext or HEXTAdapter()

    @property
    def backend(self) -> str:
        return "observation_runtime_or_hext"

    async def observe(self, payload: dict[str, Any]) -> dict[str, Any]:
        text = payload.get("raw_data") or payload.get("text") or str(payload)
        source = payload.get("source") or "nvs-mcp"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self.base_url}/v1/observe",
                    json={"text": text, "source": source, "context": payload.get("context") or {}},
                )
                if resp.status_code == 404:
                    resp = await client.post(
                        f"{self.base_url}/observe",
                        json={"text": text, "source": source},
                    )
                if resp.status_code < 400:
                    data = resp.json()
                    data.setdefault("type", "L1_ObservationObject")
                    return data
        except Exception:
            pass
        return self._hext.to_observation(text, source=str(source))
