"""Capability Graph — DAG of Ports (nodes) and compatible L-ABI edges."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from nvs_mcp.negotiation.engine import NegotiationEngine
from nvs_mcp.negotiation.models import NegotiationRequest, NegotiationStatus
from nvs_mcp.ports.models import PortObject, PortStatus
from nvs_mcp.registry.port_registry import PortRegistry


class GraphNode(BaseModel):
    port_id: str
    layer: str
    status: str
    capabilities: list[str] = Field(default_factory=list)
    input_type: str
    output_type: str


class GraphEdge(BaseModel):
    source: str
    target: str
    abi_version: str
    data_format: str
    transport: str
    negotiation_status: str = "NEGOTIATED"


class CapabilityGraph:
    """Runtime capability DAG — rebuilt from registry + negotiation, never hardcoded."""

    def __init__(self, *, registry: PortRegistry, negotiation: NegotiationEngine) -> None:
        self._registry = registry
        self._negotiation = negotiation

    def build(self) -> dict[str, Any]:
        ports = [
            p
            for p in self._registry.list_ports()
            if p.status not in {PortStatus.OFFLINE, PortStatus.MAINTENANCE}
        ]
        nodes = [self._node(p) for p in ports]
        edges: list[GraphEdge] = []
        for src in ports:
            for dst in ports:
                if src.id == dst.id:
                    continue
                if src.output.type != dst.input.type:
                    continue
                result = self._negotiation.negotiate_ports(
                    NegotiationRequest(
                        source_port_id=src.id,
                        target_port_id=dst.id,
                        acceptable_abi_versions=[dst.provider.abi_version, "v1.0-universal"],
                    )
                )
                if result.status == NegotiationStatus.NEGOTIATED:
                    edges.append(
                        GraphEdge(
                            source=src.id,
                            target=dst.id,
                            abi_version=result.compatible_abi_version or "",
                            data_format=result.data_format or "",
                            transport=result.transport or "",
                        )
                    )
        return {
            "nodes": [n.model_dump(mode="json") for n in nodes],
            "edges": [e.model_dump(mode="json") for e in edges],
            "node_count": len(nodes),
            "edge_count": len(edges),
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
        return [p for p in self._registry.list_ports() if p.output.type == output_type]

    def ports_by_input_type(self, input_type: str) -> list[PortObject]:
        return [p for p in self._registry.list_ports() if p.input.type == input_type]

    @staticmethod
    def _node(port: PortObject) -> GraphNode:
        return GraphNode(
            port_id=port.id,
            layer=port.layer,
            status=port.status.value,
            capabilities=list(port.capabilities),
            input_type=port.input.type,
            output_type=port.output.type,
        )
