"""Runtime Governance engine (RFC-NVS-0202)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any
from uuid import uuid4

from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.auth.cbac import AuthorizationError, CBACEngine
from nvs_mcp.governance.models import ExecutionBudget, ExecutionPlan, PartialExecutionOutcome
from nvs_mcp.governance.quota import QuotaEngine, QuotaExceededError


class GovernanceEngine:
    def __init__(
        self,
        *,
        cbac: CBACEngine,
        hekb: HEKBAdapter,
        quota: QuotaEngine,
        clock: Callable[[], int],
    ) -> None:
        self._cbac = cbac
        self._hekb = hekb
        self._quota = quota
        self._clock = clock
        self._plans: dict[str, ExecutionPlan] = {}
        self._pipeline_owners: dict[str, dict[str, Any]] = {}

    def store_plan(self, plan: ExecutionPlan) -> ExecutionPlan:
        hext = plan.to_hext()
        # MUST NOT persist raw token — only hash fields already on plan
        content_id = self._hekb.put_object(hext)
        plan.content_address = content_id
        self._plans[plan.id] = plan
        return plan

    def get_plan(self, plan_id: str) -> ExecutionPlan:
        try:
            return self._plans[plan_id]
        except KeyError as exc:
            raise KeyError(f"unknown plan_id: {plan_id}") from exc

    def admit_binding(
        self,
        *,
        raw_token: str,
        plan: ExecutionPlan,
    ) -> dict[str, Any]:
        payload = self._cbac.verify_token(raw_token)
        self._cbac.check_budget_cap(payload, plan.budget.max_cost_units)
        try:
            self._quota.admit(
                payload.tenant_id,
                cost_units=plan.budget.max_cost_units,
                max_concurrency=payload.resource_limits.max_concurrency,
                max_cost_units=payload.resource_limits.max_cost_units,
            )
        except QuotaExceededError as exc:
            raise AuthorizationError("ERR_QUOTA_EXCEEDED", str(exc)) from exc
        return {
            "tenant_id": payload.tenant_id,
            "root_token_hash": payload.root_token_hash,
            "agent_token_hash": self._cbac.audit_hash(raw_token),
        }

    def register_pipeline_owner(
        self,
        pipeline_id: str,
        *,
        tenant_id: str,
        root_token_hash: str,
        agent_token_hash: str,
        plan_id: str,
    ) -> None:
        self._pipeline_owners[pipeline_id] = {
            "tenant_id": tenant_id,
            "root_token_hash": root_token_hash,
            "agent_token_hash": agent_token_hash,
            "plan_id": plan_id,
            "completed_steps": [],
            "last_valid_content_id": None,
        }

    def cancel_pipeline(
        self,
        *,
        raw_token: str,
        pipeline_id: str,
        reason: str,
        detail: str | None = None,
    ) -> dict[str, Any]:
        owner = self._pipeline_owners.get(pipeline_id)
        if owner is None:
            raise KeyError(f"unknown pipeline_id: {pipeline_id}")
        self._cbac.authorize_cancel(
            raw_token,
            owner_root_hash=owner["root_token_hash"],
            owner_tenant_id=owner["tenant_id"],
        )
        outcome = PartialExecutionOutcome(
            id=f"hext_partial_{uuid4().hex[:8]}",
            cancelled_at=self._clock() // 1_000_000 if self._clock() > 10**12 else self._clock(),
            execution_plan_id=owner["plan_id"],
            agent_token_hash=owner["agent_token_hash"],
            cancellation_reason=reason,
            completed_steps=list(owner.get("completed_steps") or []),
            last_valid_content_id=owner.get("last_valid_content_id"),
        )
        hext_id = self._hekb.put_object(outcome.to_hext())
        self._quota.release(owner["tenant_id"])
        return {
            "pipeline_id": pipeline_id,
            "status": "CANCELLED",
            "freed_resources": True,
            "partial_outcome_hext_id": hext_id,
            "detail": detail,
        }

    def release_pipeline(self, pipeline_id: str) -> None:
        owner = self._pipeline_owners.pop(pipeline_id, None)
        if owner:
            self._quota.release(owner["tenant_id"])

    @staticmethod
    def estimate_cost_units(steps: list[Any]) -> int:
        # RFC-0202 normalization (reference): coarse layer-based estimate
        cost = 0
        for step in steps:
            layer = getattr(step, "layer", None) or step.get("layer")
            if layer in {"L0", "L1"}:
                cost += 1
            elif layer == "L2":
                cost += 5
            elif layer == "L3":
                cost += 2
            elif layer in {"L4", "L5", "L6"}:
                cost += 10
            else:
                cost += 1
        return max(1, cost)

    def build_plan_shell(
        self,
        *,
        plan_id: str,
        goal: str,
        tenant_id: str,
        agent_token_hash: str,
        budget: ExecutionBudget,
        steps: list[dict[str, Any]],
        estimated_latency_ms: int,
        negotiation_ids: list[str] | None = None,
        executable: bool = True,
        error_code: str | None = None,
        detail: str | None = None,
        unmet: list[str] | None = None,
    ) -> ExecutionPlan:
        return ExecutionPlan(
            id=plan_id,
            created_at=self._clock() // 1_000_000 if self._clock() > 10**12 else self._clock(),
            agent_token_hash=agent_token_hash,
            tenant_id=tenant_id,
            goal=goal,
            budget=budget,
            topology_graph={"steps": steps},
            negotiation_ids=negotiation_ids or [],
            estimated_latency_ms=estimated_latency_ms,
            executable=executable,
            error_code=error_code,
            detail=detail,
            unmet_requirements=unmet or [],
        )
