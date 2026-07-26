"""Capability Graph — DAG of Ports (nodes) and compatible L-ABI edges.

Supports local + remote nodes (RFC-0203 Global DAG). Local ports win on id clash.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from nvs_mcp.distributed.remote_registry import RemoteRegistry
from nvs_mcp.negotiation.engine import NegotiationEngine
from nvs_mcp.negotiation.models import NegotiationRequest, NegotiationStatus
from nvs_mcp.ports.models import PortObject, PortStatus
from nvs_mcp.registry.port_registry import PortRegistry, PortRegistryError


class GraphNode(BaseModel):
    port_id: str
    layer: str
    status: str
    capabilities: list[str] = Field(default_factory=list)
    input_type: str
    output_type: str
    location: str = "local"
    remote_node_id: str | None = None


class GraphEdge(BaseModel):
    source: str
    target: str
    abi_version: str
    data_format: str
    transport: str
    negotiation_status: str = "NEGOTIATED"


class CapabilityGraph:
    """Runtime capability DAG — rebuilt from registry + negotiation, never hardcoded."""

    def __init__(
        self,
        *,
        registry: PortRegistry,
        negotiation: NegotiationEngine,
        remote_registry: RemoteRegistry | None = None,
    ) -> None:
        self._registry = registry
        self._negotiation = negotiation
        self._remote_registry = remote_registry

    def set_remote_registry(self, remote_registry: RemoteRegistry | None) -> None:
        self._remote_registry = remote_registry

    def all_ports(self) -> list[PortObject]:
        """Local ports first; remote projections fill gaps (no duplicate ids)."""
        local = [
            p
            for p in self._registry.list_ports()
            if p.status not in {PortStatus.OFFLINE, PortStatus.MAINTENANCE}
        ]
        by_id = {p.id: p for p in local}
        if self._remote_registry is not None:
            for remote in self._remote_registry.list_remote_ports():
                if remote.port_id not in by_id:
                    by_id[remote.port_id] = remote.port
        return list(by_id.values())

    def port_location(self, port_id: str) -> str:
        if any(p.id == port_id for p in self._registry.list_ports()):
            return "local"
        if self._remote_registry is not None:
            try:
                self._remote_registry.get_remote_port(port_id)
                return "remote"
            except KeyError:
                pass
        return "unknown"

    def remote_node_id(self, port_id: str) -> str | None:
        if self._remote_registry is None:
            return None
        try:
            return self._remote_registry.get_remote_port(port_id).remote_node_id
        except KeyError:
            return None

    def get_port(self, port_id: str) -> PortObject:
        try:
            return self._registry.get_port(port_id)
        except (KeyError, PortRegistryError):
            if self._remote_registry is not None:
                return self._remote_registry.get_remote_port(port_id).port
            raise

    def build(self) -> dict[str, Any]:
        ports = self.all_ports()
        nodes = [self._node(p) for p in ports]
        edges: list[GraphEdge] = []
        local_ids = {p.id for p in self._registry.list_ports()}

        for src in ports:
            for dst in ports:
                if src.id == dst.id:
                    continue
                if src.output.type != dst.input.type:
                    continue
                both_local = src.id in local_ids and dst.id in local_ids
                if both_local:
                    result = self._negotiation.negotiate_ports(
                        NegotiationRequest(
                            source_port_id=src.id,
                            target_port_id=dst.id,
                            acceptable_abi_versions=[
                                dst.provider.abi_version,
                                "v1.0-universal",
                            ],
                        )
                    )
                    if result.status != NegotiationStatus.NEGOTIATED:
                        continue
                    edges.append(
                        GraphEdge(
                            source=src.id,
                            target=dst.id,
                            abi_version=result.compatible_abi_version or "",
                            data_format=result.data_format or "",
                            transport=result.transport or "",
                        )
                    )
                else:
                    # Remote-involved edge: type match + ABI family compatibility
                    if not self._abi_compatible(src, dst):
                        continue
                    edges.append(
                        GraphEdge(
                            source=src.id,
                            target=dst.id,
                            abi_version=dst.provider.abi_version,
                            data_format=dst.input.type,
                            transport="remote",
                        )
                    )
        return {
            "nodes": [n.model_dump(mode="json") for n in nodes],
            "edges": [e.model_dump(mode="json") for e in edges],
            "node_count": len(nodes),
            "edge_count": len(edges),
            "remote_node_count": sum(1 for n in nodes if n.location == "remote"),
        }

    def get_capability_graph(self) -> dict[str, Any]:
        return self.build()

    def adjacency(self) -> dict[str, list[str]]:
        graph = self.build()
        adj: dict[str, list[str]] = {n["port_id"]: [] for n in graph["nodes"]}
        for edge in graph["edges"]:
            adj.setdefault(edge["source"], []).append(edge["target"])
        return adj

    def ports_by_output_type(self, output_type: str) -> list[PortObject]:
        return [p for p in self.all_ports() if p.output.type == output_type]

    def ports_by_input_type(self, input_type: str) -> list[PortObject]:
        return [p for p in self.all_ports() if p.input.type == input_type]

    @staticmethod
    def _abi_compatible(src: PortObject, dst: PortObject) -> bool:
        a = src.provider.abi_version
        b = dst.provider.abi_version
        if a == b:
            return True
        return "universal" in a or "universal" in b

    def _node(self, port: PortObject) -> GraphNode:
        location = self.port_location(port.id)
        return GraphNode(
            port_id=port.id,
            layer=port.layer,
            status=port.status.value,
            capabilities=list(port.capabilities),
            input_type=port.input.type,
            output_type=port.output.type,
            location=location,
            remote_node_id=self.remote_node_id(port.id) if location == "remote" else None,
        )
