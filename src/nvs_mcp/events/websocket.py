"""WebSocket event transport adapter — EventBus unchanged (RFC-0201 SHOULD)."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Any

from nvs_mcp.events.types import RuntimeEvent


class WebSocketBridge:
    """In-process WebSocket-shaped fan-out. No EventBus changes required.

    Real ASGI/websocket servers can drain ``open_stream()`` the same way SSE does.
    """

    name = "websocket"

    def __init__(self, *, max_buffer: int = 512) -> None:
        self._queues: list[asyncio.Queue[RuntimeEvent]] = []
        self._frames: list[dict[str, Any]] = []
        self._max_buffer = max_buffer

    def publish_sync(self, event: RuntimeEvent) -> None:
        frame = {
            "type": "runtime_event",
            "event": event.type.value,
            "data": event.model_dump(mode="json"),
        }
        self._frames.append(frame)
        for queue in list(self._queues):
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                pass

    async def publish(self, event: RuntimeEvent) -> None:
        self.publish_sync(event)

    def open_stream(self) -> asyncio.Queue[RuntimeEvent]:
        queue: asyncio.Queue[RuntimeEvent] = asyncio.Queue(maxsize=self._max_buffer)
        self._queues.append(queue)
        return queue

    def close_stream(self, queue: asyncio.Queue[RuntimeEvent]) -> None:
        if queue in self._queues:
            self._queues.remove(queue)

    def frames(self) -> list[dict[str, Any]]:
        return list(self._frames)

    async def encode_stream(self, queue: asyncio.Queue[RuntimeEvent]) -> AsyncIterator[str]:
        """Yield JSON text frames (WebSocket text messages)."""
        try:
            while True:
                event = await queue.get()
                yield json.dumps(
                    {
                        "type": "runtime_event",
                        "event": event.type.value,
                        "data": event.model_dump(mode="json"),
                    },
                    separators=(",", ":"),
                )
        finally:
            self.close_stream(queue)
