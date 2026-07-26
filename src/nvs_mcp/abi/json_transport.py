"""JSON transport for L-ABI (v1 default)."""

from __future__ import annotations

import json

from nvs_mcp.abi.protocol import LABIPacket, Transport


class JSONTransport(Transport):
    """Canonical JSON encoding — first L-ABI transport implementation."""

    name = "json"

    def encode(self, packet: LABIPacket) -> bytes:
        return json.dumps(packet.model_dump(mode="json"), separators=(",", ":"), sort_keys=True).encode(
            "utf-8"
        )

    def decode(self, data: bytes) -> LABIPacket:
        return LABIPacket.model_validate_json(data)
