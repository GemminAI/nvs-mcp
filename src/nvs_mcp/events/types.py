"""Runtime event types (RFC-NVS-0201 / 0203)."""

from __future__ import annotations

from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class EventType(StrEnum):
    PORT_REGISTERED = "PORT_REGISTERED"
    PORT_OFFLINE = "PORT_OFFLINE"
    PORT_DEGRADED = "PORT_DEGRADED"
    PIPELINE_CREATED = "PIPELINE_CREATED"
    PIPELINE_BOUND = "PIPELINE_BOUND"
    PIPELINE_UNBOUND = "PIPELINE_UNBOUND"
    PIPELINE_FAILED = "PIPELINE_FAILED"
    TOPOLOGY_CHANGED = "TOPOLOGY_CHANGED"
    TOKEN_REVOKED = "TOKEN_REVOKED"


class RuntimeEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: f"evt_{uuid4().hex[:12]}")
    type: EventType
    timestamp_ns: int
    payload: dict[str, Any] = Field(default_factory=dict)
    tenant_id: str | None = None
