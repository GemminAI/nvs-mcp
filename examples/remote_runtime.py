#!/usr/bin/env python3
"""Phase 3 — register a fake remote runtime, discover, plan, invoke_remote."""

from __future__ import annotations

import asyncio
import json

from _common import make_runtime

from nvs_mcp.distributed import FakeRemoteRuntime, InMemoryTransport


async def main() -> None:
    rt = make_runtime()
    assert isinstance(rt.transport, InMemoryTransport)
    fake = FakeRemoteRuntime(runtime_id="node_demo_remote")
    ports = fake.attach(
        registry=rt.remote_registry,
        transport=rt.transport,
        now_ns=0,
    )
    print("registered:", json.dumps(rt.list_remote(), indent=2))
    print("discover_remote_ports:", json.dumps(rt.discover_remote_ports(), indent=2)[:800], "...")
    graph = rt.get_capability_graph()
    print(
        "graph remote_node_count:",
        graph.get("remote_node_count"),
        "edges:",
        graph.get("edge_count"),
    )
    result = await rt.invoke_remote(
        ports[0].port_id,
        {"type": "L1_ObservationObject", "raw_data": "remote hello"},
    )
    print("invoke_remote:", json.dumps(result, indent=2))
    print("metrics:", json.dumps(rt.runtime_metrics(), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
