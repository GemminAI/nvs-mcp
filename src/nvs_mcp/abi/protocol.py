"""L-ABI protocol — fixed ABI, swappable transport.

JSON is the v1 transport. FlatBuffers / gRPC / IPC / C-ABI can replace the
transport without changing the ABI contract (packet shape + invoke semantics).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class LABIPacket(BaseModel):
    """Transport-agnostic L-ABI packet (JSON projection of nvs_labi_packet_t)."""

    hext_id: str | None = None
    timestamp_ns: int = 0
    payload: dict[str, Any] = Field(default_factory=dict)
    meta: dict[str, Any] = Field(default_factory=dict)


class Transport(ABC):
    """Serializable wire encoding for LABIPacket. Implementations are swappable."""

    name: str

    @abstractmethod
    def encode(self, packet: LABIPacket) -> bytes:
        raise NotImplementedError

    @abstractmethod
    def decode(self, data: bytes) -> LABIPacket:
        raise NotImplementedError


class PortInterface(ABC):
    """Logical L-Port interface (language-independent ABI surface)."""

    @abstractmethod
    async def invoke(self, in_packet: LABIPacket) -> LABIPacket:
        raise NotImplementedError

    @abstractmethod
    def get_port_schema(self) -> dict[str, Any]:
        raise NotImplementedError
