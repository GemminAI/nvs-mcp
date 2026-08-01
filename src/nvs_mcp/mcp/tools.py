"""MCP tool handlers for RFC-NVS-0200 / 0201 / 0202 / 0203 and RFC-MCP-001."""

from __future__ import annotations

from typing import Any

from nvs_mcp.auth.cbac import AuthorizationError
from nvs_mcp.mcp.semantic import SEMANTIC_TOOL_HANDLERS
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
        raise TypeError("payload must be an object")
    result = await runtime.invoke_port(str(port_id), payload)
    return result.model_dump(mode="json")


async def health_check(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    port_id = arguments.get("port_id")
    return runtime.health_check(str(port_id) if port_id else None)


async def negotiate_ports(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.negotiate_ports(arguments)


async def get_capability_graph(
    runtime: SensOSRuntime, _arguments: dict[str, Any]
) -> dict[str, Any]:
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


async def discover_remote_ports(
    runtime: SensOSRuntime, _arguments: dict[str, Any]
) -> dict[str, Any]:
    return runtime.discover_remote_ports()


async def register_remote(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.register_remote(arguments)


async def list_remote(runtime: SensOSRuntime, _arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.list_remote()


async def heartbeat_remote(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.heartbeat_remote(arguments)


async def invoke_remote(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    port_id = arguments.get("port_id")
    payload = arguments.get("payload")
    if not port_id:
        raise ValueError("port_id is required")
    if not isinstance(payload, dict):
        raise TypeError("payload must be an object")
    return await runtime.invoke_remote(str(port_id), payload, budget=arguments.get("budget"))


async def save_checkpoint(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.save_checkpoint(arguments)


async def restore_checkpoint(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    checkpoint_id = arguments.get("checkpoint_id")
    if not checkpoint_id:
        raise ValueError("checkpoint_id is required")
    return runtime.restore_checkpoint(str(checkpoint_id))


async def runtime_metrics(runtime: SensOSRuntime, _arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.runtime_metrics()


async def query_observability(runtime: SensOSRuntime, arguments: dict[str, Any]) -> dict[str, Any]:
    return runtime.query_observability(arguments)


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
    "discover_remote_ports": discover_remote_ports,
    "register_remote": register_remote,
    "list_remote": list_remote,
    "heartbeat_remote": heartbeat_remote,
    "invoke_remote": invoke_remote,
    "save_checkpoint": save_checkpoint,
    "restore_checkpoint": restore_checkpoint,
    "runtime_metrics": runtime_metrics,
    "query_observability": query_observability,
    **SEMANTIC_TOOL_HANDLERS,
}


def tool_error(exc: Exception) -> dict[str, Any]:
    if isinstance(exc, AuthorizationError):
        return exc.to_dict()
    return {"error": type(exc).__name__, "message": str(exc)}
