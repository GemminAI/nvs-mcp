"""Pipeline binding models (RFC-NVS-0201)."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class PipelineStatus(StrEnum):
    BOUND = "BOUND"
    UNBOUND = "UNBOUND"
    RUNNING = "RUNNING"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class PipelineHandle(BaseModel):
    pipeline_id: str
    plan_id: str
    status: PipelineStatus = PipelineStatus.BOUND
    active_ports: list[str] = Field(default_factory=list)
    execution_mode: str = "STREAMING"
    max_concurrency: int = 1
    tenant_id: str
    root_token_hash: str
    agent_token_hash: str
    runtime_context: dict[str, Any] = Field(default_factory=dict)
    execution_state: dict[str, Any] = Field(default_factory=dict)
