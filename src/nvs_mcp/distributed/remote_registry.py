"""Remote Registry — register / heartbeat / metadata for remote runtimes (RFC-0203)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from nvs_mcp.distributed.remote_port import RemotePort
from nvs_mcp.ports.models import PortObject


class NodeAnnounce(BaseModel):
    """Legacy Phase 2 announce envelope (kept for backward compatibility)."""

    node_id: str
    attestation_level: str
    endpoint_quic: str | None = None
    endpoint_grpc: str | None = None
    timestamp_ns: int
    sequence_number: int
    nonce: str
    active_ports: list[dict[str, str]] = Field(default_factory=list)
    node_attestation_proof: str = ""


class RemoteRuntimeRecord(BaseModel):
    """Registered remote runtime metadata."""

    runtime_id: str
    version: str = "0.3.0"
    endpoint: str
    transport: str = "inmemory"
    capabilities: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    last_heartbeat_ns: int = 0
    status: str = "ONLINE"
    attestation_level: str = "LEVEL_1_ED25519"


class RemoteRegistry:
    """In-memory remote runtime + port index. No network I/O."""

    def __init__(self, *, max_skew_ms: int = 5000, heartbeat_ttl_ns: int = 30_000_000_000) -> None:
        self._nodes: dict[str, NodeAnnounce] = {}
        self._runtimes: dict[str, RemoteRuntimeRecord] = {}
        self._ports: dict[str, RemotePort] = {}
        self._port_owner: dict[str, str] = {}  # port_id -> runtime_id
        self._last_seq: dict[str, int] = {}
        self._max_skew_ms = max_skew_ms
        self._heartbeat_ttl_ns = heartbeat_ttl_ns

    # --- Phase 3.1 API ---

    def register_remote(
        self,
        *,
        runtime_id: str,
        endpoint: str,
        version: str = "0.3.0",
        transport: str = "inmemory",
        capabilities: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        ports: list[RemotePort] | None = None,
        now_ns: int = 0,
        attestation_level: str = "LEVEL_1_ED25519",
    ) -> dict[str, Any]:
        """Register (or replace) a remote runtime and optionally its ports."""
        record = RemoteRuntimeRecord(
            runtime_id=runtime_id,
            version=version,
            endpoint=endpoint,
            transport=transport,
            capabilities=list(capabilities or []),
            metadata=dict(metadata or {}),
            last_heartbeat_ns=now_ns,
            status="ONLINE",
            attestation_level=attestation_level,
        )
        self._runtimes[runtime_id] = record
        if ports:
            for remote in ports:
                self._index_port(runtime_id, remote)
        return record.model_dump(mode="json")

    def remove_remote(self, runtime_id: str) -> bool:
        """Unregister a remote runtime and drop its ports."""
        if runtime_id not in self._runtimes:
            return False
        del self._runtimes[runtime_id]
        stale = [pid for pid, owner in self._port_owner.items() if owner == runtime_id]
        for pid in stale:
            self._ports.pop(pid, None)
            self._port_owner.pop(pid, None)
        self._nodes.pop(runtime_id, None)
        self._last_seq.pop(runtime_id, None)
        return True

    def list_remote(self) -> list[dict[str, Any]]:
        """List registered remote runtimes with port counts."""
        out: list[dict[str, Any]] = []
        for rid, rec in self._runtimes.items():
            dump = rec.model_dump(mode="json")
            dump["port_ids"] = [pid for pid, owner in self._port_owner.items() if owner == rid]
            out.append(dump)
        return out

    def heartbeat(
        self,
        runtime_id: str,
        *,
        now_ns: int,
        capabilities: list[str] | None = None,
        ports: list[RemotePort] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """Refresh liveness for a registered remote runtime."""
        rec = self._runtimes.get(runtime_id)
        if rec is None:
            return False
        rec.last_heartbeat_ns = now_ns
        rec.status = "ONLINE"
        if capabilities is not None:
            rec.capabilities = list(capabilities)
        if metadata is not None:
            rec.metadata.update(metadata)
        if ports is not None:
            # Replace this runtime's ports
            stale = [pid for pid, owner in self._port_owner.items() if owner == runtime_id]
            for pid in stale:
                self._ports.pop(pid, None)
                self._port_owner.pop(pid, None)
            for remote in ports:
                self._index_port(runtime_id, remote)
        return True

    def is_alive(self, runtime_id: str, *, now_ns: int) -> bool:
        rec = self._runtimes.get(runtime_id)
        if rec is None:
            return False
        if rec.last_heartbeat_ns <= 0:
            return True
        return (now_ns - rec.last_heartbeat_ns) <= self._heartbeat_ttl_ns

    # --- Phase 2 compatibility ---

    def announce(self, announce: NodeAnnounce, *, now_ns: int) -> bool:
        skew_ns = abs(now_ns - announce.timestamp_ns)
        if skew_ns > self._max_skew_ms * 1_000_000:
            return False
        last = self._last_seq.get(announce.node_id, -1)
        if announce.sequence_number <= last:
            return False  # replay
        self._last_seq[announce.node_id] = announce.sequence_number
        self._nodes[announce.node_id] = announce
        endpoint = announce.endpoint_quic or announce.endpoint_grpc or f"inproc://{announce.node_id}"
        if announce.node_id not in self._runtimes:
            self.register_remote(
                runtime_id=announce.node_id,
                endpoint=endpoint,
                version="0.2.0",
                transport="inprocess",
                capabilities=[],
                now_ns=now_ns,
                attestation_level=announce.attestation_level,
            )
        else:
            self.heartbeat(announce.node_id, now_ns=now_ns)
        return True

    def register_remote_port(self, remote: RemotePort) -> None:
        owner = remote.remote_node_id
        if owner not in self._runtimes:
            self.register_remote(
                runtime_id=owner,
                endpoint=remote.remote_endpoint,
                now_ns=0,
                attestation_level=remote.attestation_level,
            )
        self._index_port(owner, remote)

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

    def _index_port(self, runtime_id: str, remote: RemotePort) -> None:
        # Ensure RemotePort node id matches owner
        if remote.remote_node_id != runtime_id:
            remote = remote.model_copy(update={"remote_node_id": runtime_id})
        self._ports[remote.port_id] = remote
        self._port_owner[remote.port_id] = runtime_id
