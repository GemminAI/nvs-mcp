"""SSE event transport adapter (RFC-NVS-0201 MUST transport)."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator

from nvs_mcp.events.types import RuntimeEvent


class SSEBridge:
    """Buffers events for HTTP SSE clients. WebSocket can share the same EventBus."""

    name = "sse"

    def __init__(self, *, max_buffer: int = 512) -> None:
        self._queues: list[asyncio.Queue[RuntimeEvent]] = []
        self._max_buffer = max_buffer

    def publish_sync(self, event: RuntimeEvent) -> None:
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

    async def encode_stream(self, queue: asyncio.Queue[RuntimeEvent]) -> AsyncIterator[str]:
        try:
            while True:
                event = await queue.get()
                data = json.dumps(event.model_dump(mode="json"), separators=(",", ":"))
                yield f"event: {event.type.value}\ndata: {data}\n\n"
        finally:
            self.close_stream(queue)
