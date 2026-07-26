"""MCP server tool surface tests."""

from __future__ import annotations

import pytest

from nvs_mcp.mcp.server import create_mcp_server
from nvs_mcp.mcp.tools import TOOL_HANDLERS
from nvs_mcp.runtime.bootstrap import build_runtime


@pytest.mark.asyncio
async def test_tool_handlers_discover_inspect_invoke(runtime) -> None:
    discovered = await TOOL_HANDLERS["discover_ports"](runtime, {})
    assert discovered["available_ports"]

    inspected = await TOOL_HANDLERS["inspect_port"](runtime, {"port_id": "L2_Mock"})
    assert inspected["type"] == "port"

    invoked = await TOOL_HANDLERS["invoke_port"](
        runtime,
        {
            "port_id": "L2_Mock",
            "payload": {"raw_data": "mcp tool test", "source": "test"},
        },
    )
    assert invoked["status"] == "OK"


def test_create_mcp_server_factory(runtime) -> None:
    server = create_mcp_server(runtime)
    assert server.name == "nvs-mcp"


@pytest.mark.asyncio
async def test_phase2_tools_registered() -> None:
    runtime = build_runtime()
    names = set(TOOL_HANDLERS)
    assert {
        "negotiate_ports",
        "get_capability_graph",
        "plan_pipeline",
        "bind_pipeline",
        "observe_pipeline",
    } <= names
    graph = await TOOL_HANDLERS["get_capability_graph"](runtime, {})
    assert graph["node_count"] >= 1
