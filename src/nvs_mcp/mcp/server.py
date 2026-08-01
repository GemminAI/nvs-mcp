"""NVS-MCP Server — factory-based (no module singleton runtime)."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Resource, TextContent, Tool
from pydantic import AnyUrl

from nvs_mcp.mcp.semantic import semantic_resource_list, semantic_tools
from nvs_mcp.mcp.tools import TOOL_HANDLERS, tool_error
from nvs_mcp.runtime.bootstrap import build_runtime
from nvs_mcp.runtime.composition import SensOSRuntime

logger = logging.getLogger("nvs_mcp")


def create_mcp_server(runtime: SensOSRuntime) -> Server:
    """Create an MCP Server bound to an injected SensOSRuntime instance."""
    server = Server("nvs-mcp")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="discover_ports",
                description="Discover available L-Ports (Layer Discovery).",
                inputSchema={"type": "object", "properties": {}},
            ),
            Tool(
                name="inspect_port",
                description="Return the HEXT Port Object for a port_id.",
                inputSchema={
                    "type": "object",
                    "properties": {"port_id": {"type": "string"}},
                    "required": ["port_id"],
                },
            ),
            Tool(
                name="invoke_port",
                description="Invoke an L-Port via L-ABI.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "port_id": {"type": "string"},
                        "payload": {"type": "object"},
                    },
                    "required": ["port_id", "payload"],
                },
            ),
            Tool(
                name="health_check",
                description="Runtime / port health check.",
                inputSchema={
                    "type": "object",
                    "properties": {"port_id": {"type": "string"}},
                },
            ),
            Tool(
                name="negotiate_ports",
                description="DLNP negotiate_ports — ABI/schema/transport/capability negotiation.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "agent_capability_token": {"type": "string"},
                        "source_port_id": {"type": "string"},
                        "target_port_id": {"type": "string"},
                        "required_capabilities": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "acceptable_abi_versions": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                    "required": ["source_port_id", "target_port_id"],
                },
            ),
            Tool(
                name="get_capability_graph",
                description="Return the Runtime Capability DAG.",
                inputSchema={"type": "object", "properties": {}},
            ),
            Tool(
                name="plan_pipeline",
                description="Plan an execution pipeline by searching the Capability Graph.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "agent_capability_token": {"type": "string"},
                        "goal": {"type": "string"},
                        "input_type": {"type": "string"},
                        "target_outputs": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "optimization_preference": {"type": "string"},
                        "constraints": {"type": "object"},
                    },
                    "required": ["goal", "target_outputs"],
                },
            ),
            Tool(
                name="bind_pipeline",
                description="Bind an execution plan into a live pipeline handle.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "agent_capability_token": {"type": "string"},
                        "plan_id": {"type": "string"},
                        "execution_mode": {"type": "string"},
                        "max_concurrency": {"type": "integer"},
                    },
                    "required": ["agent_capability_token", "plan_id"],
                },
            ),
            Tool(
                name="unbind_pipeline",
                description="Unbind a pipeline and free resources.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "agent_capability_token": {"type": "string"},
                        "pipeline_id": {"type": "string"},
                        "reason": {"type": "string"},
                    },
                    "required": ["agent_capability_token", "pipeline_id"],
                },
            ),
            Tool(
                name="observe_pipeline",
                description="Observe latency/throughput/health of a bound pipeline.",
                inputSchema={
                    "type": "object",
                    "properties": {"pipeline_id": {"type": "string"}},
                    "required": ["pipeline_id"],
                },
            ),
            Tool(
                name="cancel_pipeline",
                description="Cancel a pipeline under CBAC ownership rules (RFC-0202).",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "agent_capability_token": {"type": "string"},
                        "pipeline_id": {"type": "string"},
                        "reason": {"type": "string"},
                        "detail": {"type": "string"},
                    },
                    "required": ["agent_capability_token", "pipeline_id"],
                },
            ),
            Tool(
                name="discover_remote_ports",
                description="Discover merged local + remote L-Ports (no duplicates).",
                inputSchema={"type": "object", "properties": {}},
            ),
            Tool(
                name="register_remote",
                description="Register a remote runtime into the Remote Registry.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "runtime_id": {"type": "string"},
                        "endpoint": {"type": "string"},
                        "version": {"type": "string"},
                        "transport": {"type": "string"},
                        "capabilities": {"type": "array", "items": {"type": "string"}},
                        "ports": {"type": "array", "items": {"type": "object"}},
                    },
                    "required": ["runtime_id", "endpoint"],
                },
            ),
            Tool(
                name="list_remote",
                description="List registered remote runtimes.",
                inputSchema={"type": "object", "properties": {}},
            ),
            Tool(
                name="heartbeat_remote",
                description="Refresh remote runtime heartbeat / metadata.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "runtime_id": {"type": "string"},
                        "capabilities": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["runtime_id"],
                },
            ),
            Tool(
                name="invoke_remote",
                description="Invoke a remote L-Port via Transport abstraction.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "port_id": {"type": "string"},
                        "payload": {"type": "object"},
                        "budget": {"type": "object"},
                    },
                    "required": ["port_id", "payload"],
                },
            ),
            Tool(
                name="save_checkpoint",
                description="Save a HEXT checkpoint via HEKBAdapter.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string"},
                        "pipeline_id": {"type": "string"},
                        "step": {"type": "integer"},
                        "state": {"type": "object"},
                    },
                    "required": ["session_id"],
                },
            ),
            Tool(
                name="restore_checkpoint",
                description="Restore a checkpoint by id.",
                inputSchema={
                    "type": "object",
                    "properties": {"checkpoint_id": {"type": "string"}},
                    "required": ["checkpoint_id"],
                },
            ),
            Tool(
                name="runtime_metrics",
                description="Return RuntimeMetrics snapshot.",
                inputSchema={"type": "object", "properties": {}},
            ),
            Tool(
                name="query_observability",
                description="Query RFC-0204 draft observability histories.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "kind": {"type": "string"},
                        "session_id": {"type": "string"},
                        "pipeline_id": {"type": "string"},
                    },
                },
            ),
            *semantic_tools(),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any] | None) -> list[TextContent]:
        args = arguments or {}
        handler = TOOL_HANDLERS.get(name)
        if handler is None:
            result: dict[str, Any] = {"error": "UNKNOWN_TOOL", "tool": name}
        else:
            try:
                result = await handler(runtime, args)
            except Exception as exc:
                logger.exception("tool %s failed", name)
                result = tool_error(exc)
                result["tool"] = name
        return [TextContent(type="text", text=json.dumps(result, default=str))]

    @server.list_resources()
    async def list_resources() -> list[Resource]:
        return semantic_resource_list()

    @server.read_resource()
    async def read_resource(uri: AnyUrl) -> str:
        try:
            body = runtime.read_semantic_resource(str(uri))
        except KeyError as exc:
            raise ValueError(str(exc)) from exc
        return json.dumps(body, default=str)

    return server


async def run_stdio(runtime: SensOSRuntime | None = None) -> None:
    runtime = runtime or build_runtime()
    server = create_mcp_server(runtime)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_stdio())


if __name__ == "__main__":
    main()
