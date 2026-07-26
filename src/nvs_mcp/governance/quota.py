"""Tenant quota engine (RFC-NVS-0202)."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field


class QuotaExceededError(RuntimeError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.code = "ERR_QUOTA_EXCEEDED"


@dataclass
class TenantQuota:
    max_concurrency: int = 10
    max_cost_units: int = 1000
    active_pipelines: int = 0
    consumed_cost_units: int = 0


@dataclass
class QuotaEngine:
    _tenants: dict[str, TenantQuota] = field(default_factory=dict)
    _lock: threading.RLock = field(default_factory=threading.RLock)

    def ensure(self, tenant_id: str, *, max_concurrency: int, max_cost_units: int) -> TenantQuota:
        with self._lock:
            q = self._tenants.get(tenant_id)
            if q is None:
                q = TenantQuota(max_concurrency=max_concurrency, max_cost_units=max_cost_units)
                self._tenants[tenant_id] = q
            return q

    def admit(self, tenant_id: str, *, cost_units: int, max_concurrency: int, max_cost_units: int) -> None:
        with self._lock:
            q = self.ensure(tenant_id, max_concurrency=max_concurrency, max_cost_units=max_cost_units)
            if q.active_pipelines >= q.max_concurrency:
                raise QuotaExceededError("max_concurrency exceeded")
            if q.consumed_cost_units + cost_units > q.max_cost_units:
                raise QuotaExceededError("max_cost_units exceeded")
            q.active_pipelines += 1
            q.consumed_cost_units += cost_units

    def release(self, tenant_id: str, *, cost_units: int = 0) -> None:
        with self._lock:
            q = self._tenants.get(tenant_id)
            if q is None:
                return
            q.active_pipelines = max(0, q.active_pipelines - 1)
            if cost_units:
                q.consumed_cost_units = max(0, q.consumed_cost_units - cost_units)
