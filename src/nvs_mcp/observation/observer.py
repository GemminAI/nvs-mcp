"""Pipeline Observer — latency, throughput, health, errors, port/execution state."""

from __future__ import annotations

import time
from typing import Any

from nvs_mcp.binding.binder import PipelineBinder
from nvs_mcp.ports.models import PortStatus
from nvs_mcp.registry.port_registry import PortRegistry


class PipelineObserver:
    def __init__(self, *, binder: PipelineBinder, registry: PortRegistry) -> None:
        self._binder = binder
        self._registry = registry
        self._samples: dict[str, list[dict[str, Any]]] = {}

    def record(
        self,
        pipeline_id: str,
        *,
        latency_ms: float,
        ok: bool,
        error: str | None = None,
    ) -> None:
        self._samples.setdefault(pipeline_id, []).append(
            {
                "ts": time.time_ns(),
                "latency_ms": latency_ms,
                "ok": ok,
                "error": error,
            }
        )

    def observe_pipeline(self, pipeline_id: str) -> dict[str, Any]:
        handle = self._binder.get_handle(pipeline_id)
        samples = self._samples.get(pipeline_id, [])
        latencies = [s["latency_ms"] for s in samples]
        errors = [s for s in samples if not s["ok"]]
        port_states = []
        for port_id in handle.active_ports:
            try:
                port = self._registry.get_port(port_id)
                port_states.append(
                    {
                        "port_id": port_id,
                        "status": port.status.value,
                        "healthy": port.status in {PortStatus.READY, PortStatus.BUSY},
                    }
                )
            except Exception as exc:
                port_states.append({"port_id": port_id, "status": "UNKNOWN", "error": str(exc)})

        avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
        throughput = len(samples)  # samples observed in window (deterministic unit count)
        return {
            "pipeline_id": pipeline_id,
            "execution_status": handle.status.value,
            "latency": {
                "avg_ms": avg_latency,
                "max_ms": max(latencies) if latencies else 0.0,
                "samples": len(latencies),
            },
            "throughput": {"events": throughput},
            "health": {
                "healthy_ports": sum(1 for p in port_states if p.get("healthy")),
                "total_ports": len(port_states),
            },
            "errors": [{"error": e.get("error")} for e in errors],
            "port_state": port_states,
            "execution_state": handle.execution_state,
        }
