"""Test double — FakeRemoteRuntime wired through InMemoryTransport."""

from __future__ import annotations

from typing import Any

from nvs_mcp.distributed.remote_port import RemotePort
from nvs_mcp.distributed.remote_registry import RemoteRegistry
from nvs_mcp.distributed.transport import BudgetContext, InMemoryTransport
from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef, PortStatus


class FakeRemoteRuntime:
    """Minimal remote peer for offline distributed tests."""

    def __init__(
        self,
        *,
        runtime_id: str = "node_remote_01",
        endpoint: str = "inmem://node_remote_01",
        version: str = "0.3.0",
    ) -> None:
        self.runtime_id = runtime_id
        self.endpoint = endpoint
        self.version = version
        self.invoke_count = 0
        self._ports: list[RemotePort] = []

    def default_l2_port(self) -> RemotePort:
        port = PortObject(
            id="L2_Remote_Osaka",
            layer="L2",
            name="Remote Mock L2",
            input=PortIOContract(type="L1_ObservationObject"),
            output=PortIOContract(type="L2_SemanticFeature"),
            capabilities=["extract_semantic_features", "remote"],
            provider=PortProviderRef(implementation="mock_adapter"),
            status=PortStatus.READY,
        )
        return RemotePort(
            port=port,
            remote_node_id=self.runtime_id,
            remote_endpoint=self.endpoint,
            timeout_ms=200,
            metadata={"location": "remote"},
        )

    def attach(
        self,
        *,
        registry: RemoteRegistry,
        transport: InMemoryTransport,
        now_ns: int = 0,
        ports: list[RemotePort] | None = None,
    ) -> list[RemotePort]:
        ports = ports or [self.default_l2_port()]
        self._ports = ports
        registry.register_remote(
            runtime_id=self.runtime_id,
            endpoint=self.endpoint,
            version=self.version,
            transport=transport.name,
            capabilities=["remote_invoke", "l2"],
            ports=ports,
            now_ns=now_ns,
        )

        def handler(packet: dict[str, Any], budget: BudgetContext) -> dict[str, Any]:
            self.invoke_count += 1
            payload = packet.get("payload") or {}
            return {
                "status": "OK",
                "port_id": packet.get("port_id"),
                "remote_node_id": self.runtime_id,
                "output": {
                    "type": "L2_SemanticFeature",
                    "raw_data": payload.get("raw_data", ""),
                    "remote": True,
                },
                "budget_remaining_ms": budget.max_latency_ms - budget.accumulated_latency_ms,
            }

        transport.register_handler(self.endpoint, handler)
        return ports
