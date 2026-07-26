"""Queryable execution / negotiation / pipeline / topology history."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any
from uuid import uuid4


class ObservabilityStore:
    """RFC-0204 draft — in-memory queryable histories (no external backend)."""

    def __init__(self, *, clock: Callable[[], int]) -> None:
        self._clock = clock
        self._timeline: list[dict[str, Any]] = []
        self._negotiations: list[dict[str, Any]] = []
        self._pipelines: list[dict[str, Any]] = []
        self._topology: list[dict[str, Any]] = []

    def _stamp(self, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
        entry = {
            "id": f"obs_{uuid4().hex[:10]}",
            "kind": kind,
            "timestamp_ns": self._clock(),
            **payload,
        }
        self._timeline.append(entry)
        return entry

    def record_negotiation(self, record: dict[str, Any]) -> dict[str, Any]:
        entry = self._stamp("negotiation", record)
        self._negotiations.append(entry)
        return entry

    def record_pipeline(self, record: dict[str, Any]) -> dict[str, Any]:
        entry = self._stamp("pipeline", record)
        self._pipelines.append(entry)
        return entry

    def record_topology(self, record: dict[str, Any]) -> dict[str, Any]:
        entry = self._stamp("topology", record)
        self._topology.append(entry)
        return entry

    def record_event(self, kind: str, record: dict[str, Any]) -> dict[str, Any]:
        return self._stamp(kind, record)

    def execution_timeline(
        self,
        *,
        session_id: str | None = None,
        pipeline_id: str | None = None,
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        items = self._timeline
        if session_id is not None:
            items = [e for e in items if e.get("session_id") == session_id]
        if pipeline_id is not None:
            items = [e for e in items if e.get("pipeline_id") == pipeline_id]
        return items[-limit:]

    def negotiation_history(self, *, limit: int = 100) -> list[dict[str, Any]]:
        return self._negotiations[-limit:]

    def pipeline_history(self, *, limit: int = 100) -> list[dict[str, Any]]:
        return self._pipelines[-limit:]

    def topology_history(self, *, limit: int = 100) -> list[dict[str, Any]]:
        return self._topology[-limit:]

    def runtime_statistics(self, metrics_snapshot: dict[str, Any] | None = None) -> dict[str, Any]:
        return {
            "timeline_events": len(self._timeline),
            "negotiations": len(self._negotiations),
            "pipelines": len(self._pipelines),
            "topology_changes": len(self._topology),
            "metrics": metrics_snapshot or {},
        }
