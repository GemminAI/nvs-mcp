"""Remote Registry — node announce / remote port index (foundation only)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from nvs_mcp.distributed.remote_port import RemotePort
from nvs_mcp.ports.models import PortObject


class NodeAnnounce(BaseModel):
    node_id: str
    attestation_level: str
    endpoint_quic: str | None = None
    endpoint_grpc: str | None = None
    timestamp_ns: int
    sequence_number: int
    nonce: str
    active_ports: list[dict[str, str]] = Field(default_factory=list)
    node_attestation_proof: str = ""


class RemoteRegistry:
    """In-memory remote port index. Replay protection without network I/O."""

    def __init__(self, *, max_skew_ms: int = 5000) -> None:
        self._nodes: dict[str, NodeAnnounce] = {}
        self._ports: dict[str, RemotePort] = {}
        self._last_seq: dict[str, int] = {}
        self._max_skew_ms = max_skew_ms

    def announce(self, announce: NodeAnnounce, *, now_ns: int) -> bool:
        skew_ns = abs(now_ns - announce.timestamp_ns)
        if skew_ns > self._max_skew_ms * 1_000_000:
            return False
        last = self._last_seq.get(announce.node_id, -1)
        if announce.sequence_number <= last:
            return False  # replay
        self._last_seq[announce.node_id] = announce.sequence_number
        self._nodes[announce.node_id] = announce
        return True

    def register_remote_port(self, remote: RemotePort) -> None:
        self._ports[remote.port_id] = remote

    def get_remote_port(self, port_id: str) -> RemotePort:
        try:
            return self._ports[port_id]
        except KeyError as exc:
            raise KeyError(f"unknown remote port: {port_id}") from exc

    def list_remote_ports(self) -> list[RemotePort]:
        return list(self._ports.values())

    def local_projection(self) -> list[PortObject]:
        return [r.port for r in self._ports.values()]

    def nodes(self) -> dict[str, Any]:
        return {nid: n.model_dump(mode="json") for nid, n in self._nodes.items()}
