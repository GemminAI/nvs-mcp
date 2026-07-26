"""VirtualPortProxy — async remote invoke via Transport interface only."""

from __future__ import annotations

from typing import Any

from nvs_mcp.distributed.remote_port import RemotePort
from nvs_mcp.distributed.transport import BudgetContext, DistributedTransport
from nvs_mcp.ports.models import PortObject


class VirtualPortProxy:
    """nvs_remote_vport_proxy_t analogue in Python — explicit timeout, async hook."""

    def __init__(self, remote: RemotePort, transport: DistributedTransport) -> None:
        self.remote = remote
        self.transport = transport

    @property
    def port(self) -> PortObject:
        return self.remote.port

    async def invoke_async(
        self,
        payload: dict[str, Any],
        *,
        budget: BudgetContext | None = None,
    ) -> dict[str, Any]:
        budget = budget or BudgetContext()
        return await self.transport.send(
            self.remote.remote_endpoint,
            {
                "port_id": self.remote.port_id,
                "payload": payload,
                "remote_node_id": self.remote.remote_node_id,
            },
            budget=budget,
            timeout_ms=self.remote.timeout_ms,
        )
