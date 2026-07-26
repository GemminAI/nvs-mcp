"""In-process Runtime Event Bus — SSE first; WebSocket-ready interface."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import AsyncIterator, Callable
from typing import Protocol

from nvs_mcp.events.types import EventType, RuntimeEvent


class EventTransport(Protocol):
    """Swappable fan-out transport (SSE now, WebSocket later)."""

    name: str

    async def publish(self, event: RuntimeEvent) -> None: ...


class EventBus:
    """Pub/sub bus without module globals; instances are DI-injected."""

    def __init__(self, *, clock: Callable[[], int]) -> None:
        self._clock = clock
        self._subscribers: list[asyncio.Queue[RuntimeEvent]] = []
        self._history: list[RuntimeEvent] = []
        self._lock = threading.RLock()
        self._transports: list[EventTransport] = []

    def attach_transport(self, transport: EventTransport) -> None:
        self._transports.append(transport)

    def publish(
        self,
        event_type: EventType,
        payload: dict | None = None,
        *,
        tenant_id: str | None = None,
    ) -> RuntimeEvent:
        event = RuntimeEvent(
            type=event_type,
            timestamp_ns=self._clock(),
            payload=payload or {},
            tenant_id=tenant_id,
        )
        with self._lock:
            self._history.append(event)
            subscribers = list(self._subscribers)
        for queue in subscribers:
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                pass
        for transport in self._transports:
            publish_sync = getattr(transport, "publish_sync", None)
            if callable(publish_sync):
                publish_sync(event)
                continue
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(transport.publish(event))
            except RuntimeError:
                pass
        return event

    def subscribe(self, *, maxsize: int = 256) -> asyncio.Queue[RuntimeEvent]:
        queue: asyncio.Queue[RuntimeEvent] = asyncio.Queue(maxsize=maxsize)
        with self._lock:
            self._subscribers.append(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[RuntimeEvent]) -> None:
        with self._lock:
            if queue in self._subscribers:
                self._subscribers.remove(queue)

    def history(self) -> list[RuntimeEvent]:
        with self._lock:
            return list(self._history)

    async def stream(self) -> AsyncIterator[RuntimeEvent]:
        queue = self.subscribe()
        try:
            while True:
                yield await queue.get()
        finally:
            self.unsubscribe(queue)
