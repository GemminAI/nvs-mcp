"""RemotePort abstraction (RFC-NVS-0203)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from nvs_mcp.ports.models import PortObject


class RemotePort(BaseModel):
    """Logical remote L-Port descriptor — no sockets here."""

    port: PortObject
    remote_node_id: str
    remote_endpoint: str
    attestation_level: str = "LEVEL_1_ED25519"
    timeout_ms: int = 5000
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def port_id(self) -> str:
        return self.port.id
