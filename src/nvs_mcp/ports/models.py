"""L-Port object model — ports are HEXT objects (type: port)."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class PortStatus(StrEnum):
    READY = "READY"
    BUSY = "BUSY"
    OFFLINE = "OFFLINE"
    ERROR = "ERROR"
    MAINTENANCE = "MAINTENANCE"


class PortIOContract(BaseModel):
    type: str
    schema_uri: str | None = None


class PortProviderRef(BaseModel):
    """Provider is resolved via DI; never constructed inline by callers."""

    implementation: str
    abi_version: str = "v1.0-universal"


class PortObject(BaseModel):
    """Self-descriptive L-Port expressed as a HEXT object (type: port)."""

    type: str = "port"
    id: str
    layer: str
    name: str | None = None
    version: str = "1.0.0"
    input: PortIOContract
    output: PortIOContract
    capabilities: list[str] = Field(default_factory=list)
    provider: PortProviderRef
    status: PortStatus = PortStatus.READY

    def to_hext(self) -> dict[str, Any]:
        return self.model_dump(mode="json")

    def summary(self) -> dict[str, str]:
        return {
            "port_id": self.id,
            "layer": self.layer,
            "status": self.status.value,
        }


class InvokeRequest(BaseModel):
    port_id: str
    payload: dict[str, Any]


class InvokeResult(BaseModel):
    port_id: str
    status: str
    input: dict[str, Any]
    output: dict[str, Any]
    provider: str
    hext: dict[str, Any] | None = None
    hekb_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
