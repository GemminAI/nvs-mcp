"""RuntimeMetrics — lightweight in-process counters and latency samples."""

from __future__ import annotations

import statistics
from typing import Any


class RuntimeMetrics:
    """Collect pipeline / invoke / planner / negotiation / bind / remote metrics."""

    def __init__(self) -> None:
        self.pipeline_count: int = 0
        self.cancellation_count: int = 0
        self.remote_call_count: int = 0
        self._invoke_latency_ms: list[float] = []
        self._planner_latency_ms: list[float] = []
        self._negotiation_latency_ms: list[float] = []
        self._bind_latency_ms: list[float] = []

    def record_pipeline(self) -> None:
        self.pipeline_count += 1

    def record_cancellation(self) -> None:
        self.cancellation_count += 1

    def record_remote_call(self) -> None:
        self.remote_call_count += 1

    def record_invoke_latency(self, ms: float) -> None:
        self._invoke_latency_ms.append(ms)

    def record_planner_latency(self, ms: float) -> None:
        self._planner_latency_ms.append(ms)

    def record_negotiation_latency(self, ms: float) -> None:
        self._negotiation_latency_ms.append(ms)

    def record_bind_latency(self, ms: float) -> None:
        self._bind_latency_ms.append(ms)

    @staticmethod
    def _summary(samples: list[float]) -> dict[str, float]:
        if not samples:
            return {"count": 0, "avg_ms": 0.0, "p50_ms": 0.0, "max_ms": 0.0}
        return {
            "count": float(len(samples)),
            "avg_ms": float(statistics.fmean(samples)),
            "p50_ms": float(statistics.median(samples)),
            "max_ms": float(max(samples)),
        }

    def snapshot(self) -> dict[str, Any]:
        return {
            "pipeline_count": self.pipeline_count,
            "cancellation_count": self.cancellation_count,
            "remote_call_count": self.remote_call_count,
            "invoke_latency": self._summary(self._invoke_latency_ms),
            "planner_latency": self._summary(self._planner_latency_ms),
            "negotiation_latency": self._summary(self._negotiation_latency_ms),
            "bind_latency": self._summary(self._bind_latency_ms),
        }
