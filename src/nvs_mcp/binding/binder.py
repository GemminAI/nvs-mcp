"""Pipeline Binding — creates handles, runtime context, execution state."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from nvs_mcp.auth.cbac import AuthorizationError, CBACEngine, LAYER_SCOPE
from nvs_mcp.binding.models import PipelineHandle, PipelineStatus
from nvs_mcp.events.bus import EventBus
from nvs_mcp.events.types import EventType
from nvs_mcp.governance.engine import GovernanceEngine


class PipelineBinder:
    def __init__(
        self,
        *,
        governance: GovernanceEngine,
        cbac: CBACEngine,
        events: EventBus,
    ) -> None:
        self._governance = governance
        self._cbac = cbac
        self._events = events
        self._handles: dict[str, PipelineHandle] = {}

    def bind_pipeline(
        self,
        *,
        plan_id: str,
        agent_capability_token: str,
        execution_mode: str = "STREAMING",
        max_concurrency: int = 5,
    ) -> dict[str, Any]:
        plan = self._governance.get_plan(plan_id)
        if not plan.executable:
            raise AuthorizationError(
                plan.error_code or "PLAN_NOT_EXECUTABLE",
                plan.detail or "plan is not executable",
                unmet=plan.unmet_requirements,
            )
        steps = plan.topology_graph.get("steps") or []
        layers = [s.get("layer") for s in steps if s.get("layer")]
        needed = {LAYER_SCOPE[layer] for layer in layers if layer in LAYER_SCOPE}
        needed.add("scope:pipeline_manage")
        self._cbac.require_scopes(agent_capability_token, needed)
        owner = self._governance.admit_binding(raw_token=agent_capability_token, plan=plan)
        active_ports = [s["port_id"] for s in steps]
        pipeline_id = f"pipe_{uuid4().hex[:8]}"
        handle = PipelineHandle(
            pipeline_id=pipeline_id,
            plan_id=plan_id,
            status=PipelineStatus.BOUND,
            active_ports=active_ports,
            execution_mode=execution_mode,
            max_concurrency=max_concurrency,
            tenant_id=owner["tenant_id"],
            root_token_hash=owner["root_token_hash"],
            agent_token_hash=owner["agent_token_hash"],
            runtime_context={
                "goal": plan.goal,
                "budget": plan.budget.model_dump(mode="json"),
            },
            execution_state={"completed_steps": [], "errors": []},
        )
        self._handles[pipeline_id] = handle
        self._governance.register_pipeline_owner(
            pipeline_id,
            tenant_id=owner["tenant_id"],
            root_token_hash=owner["root_token_hash"],
            agent_token_hash=owner["agent_token_hash"],
            plan_id=plan_id,
        )
        self._events.publish(
            EventType.PIPELINE_BOUND,
            {"pipeline_id": pipeline_id, "plan_id": plan_id, "active_ports": active_ports},
            tenant_id=owner["tenant_id"],
        )
        self._events.publish(
            EventType.PIPELINE_CREATED,
            {"pipeline_id": pipeline_id, "plan_id": plan_id},
            tenant_id=owner["tenant_id"],
        )
        return {
            "pipeline_id": pipeline_id,
            "status": PipelineStatus.BOUND.value,
            "active_ports": active_ports,
        }

    def unbind_pipeline(
        self,
        *,
        pipeline_id: str,
        agent_capability_token: str,
        reason: str = "TASK_COMPLETED",
    ) -> dict[str, Any]:
        handle = self._handles.get(pipeline_id)
        if handle is None:
            raise KeyError(f"unknown pipeline_id: {pipeline_id}")
        self._cbac.authorize_cancel(
            agent_capability_token,
            owner_root_hash=handle.root_token_hash,
            owner_tenant_id=handle.tenant_id,
        )
        handle.status = PipelineStatus.UNBOUND
        self._governance.release_pipeline(pipeline_id)
        self._events.publish(
            EventType.PIPELINE_UNBOUND,
            {"pipeline_id": pipeline_id, "reason": reason},
            tenant_id=handle.tenant_id,
        )
        del self._handles[pipeline_id]
        return {
            "pipeline_id": pipeline_id,
            "status": PipelineStatus.UNBOUND.value,
            "freed_resources": True,
        }

    def get_handle(self, pipeline_id: str) -> PipelineHandle:
        try:
            return self._handles[pipeline_id]
        except KeyError as exc:
            raise KeyError(f"unknown pipeline_id: {pipeline_id}") from exc

    def list_handles(self) -> list[PipelineHandle]:
        return list(self._handles.values())

    def drop(self, pipeline_id: str) -> None:
        """Drop local handle after governance cancel (resources already released)."""
        self._handles.pop(pipeline_id, None)
