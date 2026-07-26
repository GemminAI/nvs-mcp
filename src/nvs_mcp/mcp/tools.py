"""MCP tool handlers for RFC-NVS-0200 / 0201 / 0202."""

from __future__ import annotations

from typing import Any

from nvs_mcp.auth.cbac import AuthorizationError
from nvs_mcp.runtime.composition import SensOSRuntime


async def discover_ports(runtime: SensOSRuntime, _arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.discover_ports()


async def inspect_port(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    port_id = arguments.get("port_id")
    if not port_id:
        raise ValueError("port_id is required")
    return runtime.inspect_port(str(port_id))


async def invoke_port(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    port_id = arguments.get("port_id")
    payload = arguments.get("payload")
    if not port_id:
        raise ValueError("port_id is required")
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    result = await runtime.invoke_port(str(port_id), payload)
    return result.model_dump(mode="json")


async def health_check(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    port_id = arguments.get("port_id")
    return runtime.health_check(str(port_id) if port_id else None)


async def negotiate_ports(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.negotiate_ports(arguments)


async def get_capability_graph(runtime: SensOSRuntime, _arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.get_capability_graph()


async def plan_pipeline(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.plan_pipeline(arguments)


async def bind_pipeline(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.bind_pipeline(arguments)


async def unbind_pipeline(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.unbind_pipeline(arguments)


async def observe_pipeline(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.observe_pipeline(arguments)


async def cancel_pipeline(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.cancel_pipeline(arguments)


TOOL_HANDLERS = {
    "discover_ports": discover_ports,
    "inspect_port": inspect_port,
    "invoke_port": invoke_port,
    "health_check": health_check,
    "negotiate_ports": negotiate_ports,
    "get_capability_graph": get_capability_graph,
    "plan_pipeline": plan_pipeline,
    "bind_pipeline": bind_pipeline,
    "unbind_pipeline": unbind_pipeline,
    "observe_pipeline": observe_pipeline,
    "cancel_pipeline": cancel_pipeline,
}


def tool_error(exc: Exception) -> dict[str, Any]:
    if isinstance(exc, AuthorizationError):
        return exc.to_dict()
    return {"error": type(exc).__name__, "message": str(exc)}
