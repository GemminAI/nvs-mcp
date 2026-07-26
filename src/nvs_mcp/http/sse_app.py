"""Minimal SSE HTTP surface for Runtime Event Bus (RFC-0201 MUST)."""

from __future__ import annotations

from collections.abc import AsyncIterator

from nvs_mcp.events.sse import SSEBridge
from nvs_mcp.runtime.composition import SensOSRuntime


async def event_stream(runtime: SensOSRuntime) -> AsyncIterator[str]:
    bridge: SSEBridge = runtime.sse
    queue = bridge.open_stream()
    async for chunk in bridge.encode_stream(queue):
        yield chunk
