"""Distributed transport interface — no network logic in Runtime Core (RFC-0203)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class BudgetContext(BaseModel):
    max_latency_ms: int = 200
    accumulated_latency_ms: int = 0
    agent_token_hash: str = ""
    root_token_hash: str = ""


class DistributedTransport(ABC):
    """Abstract transport. Runtime Core depends only on this interface."""

    name: str

    @abstractmethod
    async def send(
        self,
        endpoint: str,
        packet: dict[str, Any],
        *,
        budget: BudgetContext,
        timeout_ms: int,
    ) -> dict[str, Any]:
        raise NotImplementedError


class InMemoryTransport(DistributedTransport):
    """Deterministic in-memory transport for tests — not a network implementation."""

    name = "inmemory"

    def __init__(self) -> None:
        self._handlers: dict[str, Any] = {}
        self.call_count: int = 0

    def register_handler(self, endpoint: str, handler) -> None:
        self._handlers[endpoint] = handler

    async def send(
        self,
        endpoint: str,
        packet: dict[str, Any],
        *,
        budget: BudgetContext,
        timeout_ms: int,
    ) -> dict[str, Any]:
        self.call_count += 1
        handler = self._handlers.get(endpoint)
        if handler is None:
            return {"status": "UNREACHABLE", "endpoint": endpoint, "timeout_ms": timeout_ms}
        result = handler(packet, budget)
        if hasattr(result, "__await__"):
            return await result
        return result


# Backward-compatible alias (Phase 2 name).
InProcessTransport = InMemoryTransport
