#!/usr/bin/env python3
"""Phase 3 — WebSocketBridge receives EventBus fan-out (SSE unchanged)."""

from __future__ import annotations

import json

from _common import make_runtime

from nvs_mcp.events import EventType


def main() -> None:
    rt = make_runtime()
    assert rt.websocket is not None
    queue = rt.websocket.open_stream()

    rt.events.publish(EventType.TOPOLOGY_CHANGED, {"reason": "demo"})
    rt.events.publish(EventType.PIPELINE_CREATED, {"pipeline_id": "pipe_demo"})

    events = []
    while not queue.empty():
        events.append(queue.get_nowait().model_dump(mode="json"))

    print("websocket frames:", json.dumps(rt.websocket.frames(), indent=2))
    print("streamed events:", json.dumps(events, indent=2))
    print("sse still attached:", rt.sse.name)
    print("observability:", json.dumps(rt.query_observability({"kind": "topology"}), indent=2))


if __name__ == "__main__":
    main()
