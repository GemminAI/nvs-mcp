"""Negotiation models (RFC-NVS-0201)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class NegotiationStatus(StrEnum):
    NEGOTIATED = "NEGOTIATED"
    FAILED = "FAILED"
    INCOMPATIBLE = "INCOMPATIBLE"


class NegotiationRequest(BaseModel):
    agent_capability_token: str | None = None
    source_port_id: str
    target_port_id: str
    required_capabilities: list[str] = Field(default_factory=list)
    acceptable_abi_versions: list[str] = Field(default_factory=list)
    acceptable_transports: list[str] = Field(default_factory=lambda: ["json"])
    acceptable_data_formats: list[str] = Field(
        default_factory=lambda: ["application/hext+json"]
    )


class NegotiationResult(BaseModel):
    status: NegotiationStatus
    compatible_abi_version: str | None = None
    data_format: str | None = None
    transport: str | None = None
    transformation_required: bool = False
    negotiation_id: str | None = None
    ttl_seconds: int = 3600
    reason: str | None = None
    unmet_requirements: list[str] = Field(default_factory=list)
