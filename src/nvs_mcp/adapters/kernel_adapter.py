"""KernelAdapter — delegates geometry / meaning physics to NVS-Kernel.

Does NOT implement curvature, risk, EMA, or safety control. Runtime only forwards.
"""

from __future__ import annotations

import os
from typing import Any

import httpx


class KernelAdapter:
    """HTTP/ABI adapter to NVS-Kernel. Offline returns deferred status."""

    def __init__(self, *, base_url: str | None = None) -> None:
        self.base_url = (
            base_url
            or os.getenv("NVS_KERNEL_URL")
            or os.getenv("KERNEL_URL")
            or "http://127.0.0.1:8000"
        ).rstrip("/")

    @property
    def backend(self) -> str:
        return "nvs_kernel_http"

    async def health(self) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.get(f"{self.base_url}/health")
                if resp.status_code == 200:
                    return {"backend": self.backend, "healthy": True, "detail": resp.json()}
                return {"backend": self.backend, "healthy": False, "status_code": resp.status_code}
        except (httpx.HTTPError, OSError, ValueError, TypeError) as exc:
            return {"backend": self.backend, "healthy": False, "error": str(exc), "deferred": True}

    async def compute_geometry(self, hext_object: dict[str, Any]) -> dict[str, Any]:
        """Forward to Kernel; never compute geometry locally."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    f"{self.base_url}/v1/geometry",
                    json={"object": hext_object},
                )
                if resp.status_code == 404:
                    # Alternate ABI path used by some kernels
                    resp = await client.post(
                        f"{self.base_url}/geometry",
                        json={"object": hext_object},
                    )
                resp.raise_for_status()
                return {
                    "type": "L4_GeometricState",
                    "delegated": True,
                    "result": resp.json(),
                    "provider": "nvs_kernel",
                }
        except (httpx.HTTPError, OSError, ValueError, TypeError) as exc:
            return {
                "type": "L4_GeometricState",
                "delegated": True,
                "status": "DEFERRED",
                "reason": "NVS-Kernel unavailable; geometry is Kernel responsibility",
                "error": str(exc),
                "provider": "nvs_kernel",
            }

    async def execute_reflex(
        self,
        bytecode: Any,
        *,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Dispatch Executable Reflex bytecode to NVS-Kernel (RFC-MCP-001 runtime.execute).

        Runtime does not interpret bytecode locally.
        """
        payload = {"bytecode": bytecode, "context": context or {}}
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(f"{self.base_url}/v1/execute", json=payload)
                if resp.status_code == 404:
                    resp = await client.post(f"{self.base_url}/execute", json=payload)
                resp.raise_for_status()
                return {
                    "semantic_tool": "runtime.execute",
                    "delegated": True,
                    "status": "OK",
                    "result": resp.json(),
                    "provider": "nvs_kernel",
                }
        except (httpx.HTTPError, OSError, ValueError, TypeError) as exc:
            return {
                "semantic_tool": "runtime.execute",
                "delegated": True,
                "status": "DEFERRED",
                "reason": "NVS-Kernel unavailable; reflex execution is Kernel responsibility",
                "error": str(exc),
                "provider": "nvs_kernel",
            }
