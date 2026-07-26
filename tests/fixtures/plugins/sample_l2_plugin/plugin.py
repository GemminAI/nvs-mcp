"""Sample hot-loadable L2 plugin."""

from __future__ import annotations

from nvs_mcp.ports.models import PortObject


def create_port(port: PortObject) -> PortObject:
    port.name = port.name or "Sample Hot-Loaded L2 Plugin"
    return port
