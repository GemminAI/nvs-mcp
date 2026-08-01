"""RFC-MCP-001 SensOS Semantic Extension — MCP Tools & Resources.

Thin wrappers over SensOSRuntime. Does not redefine upstream MCP primitives.
"""

from __future__ import annotations

from typing import Any

from mcp.types import Resource, Tool

from nvs_mcp.runtime.composition import SensOSRuntime

SEMANTIC_RESOURCES: list[tuple[str, str, str]] = [
    ("hekb://context/current", "HEKB Current Context", "Real-time active reasoning context."),
    ("hekb://causal/graph", "HEKB Causal Graph", "Current causal dynamics model snapshot."),
    ("hekb://world/state", "HEKB World State", "Global environmental state representation."),
    ("cal://descriptor/self", "CAL Self Descriptor", "Active agent capability descriptor."),
    ("runtime://audit/latest", "Runtime Audit Latest", "Most recent execution audit trail."),
]


async def hekb_query(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    if not arguments.get("query"):
        raise ValueError("query is required")
    return runtime.hekb_query(arguments)


async def hekb_causal_graph(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.hekb_causal_graph(arguments)


async def hekb_context_project(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.hekb_context_project(arguments)


async def cal_negotiate(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.cal_negotiate(arguments)


async def cal_get_descriptor(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.cal_get_descriptor(arguments)


async def runtime_execute(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return await runtime.runtime_execute(arguments)


async def runtime_audit(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.runtime_audit(arguments)


async def hext_observe(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return await runtime.hext_observe(arguments)


SEMANTIC_TOOL_HANDLERS = {
    "hekb.query": hekb_query,
    "hekb.causal_graph": hekb_causal_graph,
    "hekb.context_project": hekb_context_project,
    "cal.negotiate": cal_negotiate,
    "cal.get_descriptor": cal_get_descriptor,
    "runtime.execute": runtime_execute,
    "runtime.audit": runtime_audit,
    "hext.observe": hext_observe,
}


def semantic_tools() -> list[Tool]:
    return [
        Tool(
            name="hekb.query",
            description="RFC-MCP-001: Execute semantic search on the Hyper-Dimensional Knowledge Base.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "limit": {"type": "integer"},
                    "filters": {"type": "object"},
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="hekb.causal_graph",
            description="RFC-MCP-001: Traverse the causal dynamics model.",
            inputSchema={
                "type": "object",
                "properties": {
                    "root_id": {"type": "string"},
                    "depth": {"type": "integer"},
                },
            },
        ),
        Tool(
            name="hekb.context_project",
            description="RFC-MCP-001: Project causal subgraphs into the reasoning context.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "object_ids": {"type": "array", "items": {"type": "string"}},
                    "limit": {"type": "integer"},
                },
            },
        ),
        Tool(
            name="cal.negotiate",
            description="RFC-MCP-001: Initiate Capability Negotiation given Intent and Context.",
            inputSchema={
                "type": "object",
                "properties": {
                    "intent": {"type": "string"},
                    "context": {"type": "object"},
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
            },
        ),
        Tool(
            name="cal.get_descriptor",
            description="RFC-MCP-001: Retrieve the current Self-HEXT Descriptor.",
            inputSchema={
                "type": "object",
                "properties": {"port_id": {"type": "string"}},
            },
        ),
        Tool(
            name="runtime.execute",
            description=(
                "RFC-MCP-001: Dispatch Executable Reflex bytecode to NVS-Kernel, "
                "or invoke a port when port_id+payload are provided."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "bytecode": {},
                    "reflex": {},
                    "context": {"type": "object"},
                    "port_id": {"type": "string"},
                    "payload": {"type": "object"},
                },
            },
        ),
        Tool(
            name="runtime.audit",
            description="RFC-MCP-001: Fetch the deterministic audit trail for an experience.",
            inputSchema={
                "type": "object",
                "properties": {
                    "experience_id": {"type": "string"},
                    "session_id": {"type": "string"},
                    "pipeline_id": {"type": "string"},
                    "limit": {"type": "integer"},
                },
            },
        ),
        Tool(
            name="hext.observe",
            description="RFC-MCP-001: Retrieve semantic state via the Observation ABI.",
            inputSchema={
                "type": "object",
                "properties": {
                    "raw_data": {"type": "string"},
                    "text": {"type": "string"},
                    "input": {},
                    "source": {"type": "string"},
                    "context": {"type": "object"},
                },
            },
        ),
    ]


def semantic_resource_list() -> list[Resource]:
    return [
        Resource(uri=uri, name=name, description=description, mimeType="application/json")
        for uri, name, description in SEMANTIC_RESOURCES
    ]
