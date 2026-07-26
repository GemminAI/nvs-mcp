"""Governance / execution plan models (RFC-NVS-0202)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ExecutionBudget(BaseModel):
    max_latency_ms: int = 200
    max_cost_units: int = 100
    priority: str = "NORMAL"


class PipelineStep(BaseModel):
    step: int
    layer: str
    port_id: str
    abi_version: str = "v1.0-universal"


class ExecutionPlan(BaseModel):
    """HEXT object type: execution_plan."""

    type: str = "execution_plan"
    id: str
    layer: str = "L3"
    created_at: int
    agent_token_hash: str
    tenant_id: str
    goal: str
    budget: ExecutionBudget
    topology_graph: dict[str, Any] = Field(default_factory=dict)
    negotiation_ids: list[str] = Field(default_factory=list)
    content_address: str | None = None
    executable: bool = True
    error_code: str | None = None
    detail: str | None = None
    unmet_requirements: list[str] = Field(default_factory=list)
    estimated_latency_ms: int = 0
    ttl_seconds: int = 600

    def to_hext(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class PartialExecutionOutcome(BaseModel):
    type: str = "partial_execution_outcome"
    id: str
    layer: str = "L3"
    cancelled_at: int
    execution_plan_id: str
    agent_token_hash: str
    cancellation_reason: str
    completed_steps: list[int] = Field(default_factory=list)
    last_valid_content_id: str | None = None

    def to_hext(self) -> dict[str, Any]:
        return self.model_dump(mode="json")
