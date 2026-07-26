"""L-ABI dispatch — routes invoke through fixed ABI + selected transport."""

from __future__ import annotations

import time
from typing import Any

from nvs_mcp.abi.json_transport import JSONTransport
from nvs_mcp.abi.protocol import LABIPacket, Transport
from nvs_mcp.ports.models import PortObject
from nvs_mcp.providers.base import LayerProvider


class LABIDispatcher:
    """Dispatch Input → Provider → Output through a swappable Transport."""

    def __init__(self, transport: Transport | None = None) -> None:
        self._transport = transport or JSONTransport()

    @property
    def transport_name(self) -> str:
        return self._transport.name

    def wrap_input(self, payload: dict[str, Any], *, hext_id: str | None = None) -> LABIPacket:
        return LABIPacket(
            hext_id=hext_id,
            timestamp_ns=time.time_ns(),
            payload=payload,
            meta={"transport": self._transport.name},
        )

    async def dispatch(
        self,
        provider: LayerProvider,
        port: PortObject,
        payload: dict[str, Any],
    ) -> LABIPacket:
        in_packet = self.wrap_input(payload)
        # Round-trip through transport to keep ABI/transport boundary honest.
        wire = self._transport.encode(in_packet)
        decoded = self._transport.decode(wire)
        out_payload = await provider.invoke(decoded.payload, port)
        return LABIPacket(
            hext_id=out_payload.get("hext_id") or out_payload.get("id"),
            timestamp_ns=time.time_ns(),
            payload=out_payload,
            meta={
                "transport": self._transport.name,
                "provider": provider.name,
                "port_id": port.id,
                "layer": port.layer,
            },
        )
