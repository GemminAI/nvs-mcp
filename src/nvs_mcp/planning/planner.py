"""Pipeline Planner — searches Capability Graph (no hardcoded routes)."""

from __future__ import annotations

from collections import deque
from typing import Any
from uuid import uuid4

from nvs_mcp.auth.cbac import AuthorizationError, CBACEngine, LAYER_SCOPE
from nvs_mcp.governance.engine import GovernanceEngine
from nvs_mcp.governance.models import ExecutionBudget, ExecutionPlan
from nvs_mcp.graph.capability_graph import CapabilityGraph
from nvs_mcp.ports.models import PortObject
from nvs_mcp.registry.port_registry import PortRegistry


class PipelinePlanner:
    """Graph search planner. Optimization preference only ranks candidate paths."""

    def __init__(
        self,
        *,
        registry: PortRegistry,
        graph: CapabilityGraph,
        governance: GovernanceEngine,
        cbac: CBACEngine,
    ) -> None:
        self._registry = registry
        self._graph = graph
        self._governance = governance
        self._cbac = cbac

    def plan_pipeline(
        self,
        *,
        goal: str,
        input_type: str,
        target_outputs: list[str],
        optimization_preference: str = "LOW_LATENCY",
        constraints: dict[str, Any] | None = None,
        agent_capability_token: str | None = None,
        max_cost_units: int | None = None,
        max_latency_ms: int | None = None,
    ) -> ExecutionPlan:
        constraints = constraints or {}
        max_latency_ms = max_latency_ms or int(constraints.get("max_latency_ms", 200))
        budget_cost = max_cost_units or int(constraints.get("max_cost_units", 100))
        require_store = bool(constraints.get("require_immutable_store", False))

        tenant_id = "anonymous"
        agent_token_hash = "anonymous"
        if agent_capability_token:
            try:
                payload = self._cbac.verify_token(agent_capability_token)
                tenant_id = payload.tenant_id
                agent_token_hash = self._cbac.audit_hash(agent_capability_token)
                self._cbac.check_budget_cap(payload, budget_cost)
            except AuthorizationError as exc:
                return self._failed_plan(
                    goal=goal,
                    tenant_id=tenant_id,
                    agent_token_hash=agent_token_hash,
                    budget=ExecutionBudget(max_latency_ms=max_latency_ms, max_cost_units=budget_cost),
                    error_code=exc.code,
                    detail=exc.message,
                    unmet=exc.unmet,
                )

        paths = self._search_paths(input_type, target_outputs, require_store=require_store)
        if not paths:
            return self._failed_plan(
                goal=goal,
                tenant_id=tenant_id,
                agent_token_hash=agent_token_hash,
                budget=ExecutionBudget(max_latency_ms=max_latency_ms, max_cost_units=budget_cost),
                error_code="NO_PATH",
                detail="no path in capability graph for goal",
            )

        ranked = self._rank(paths, optimization_preference)
        chosen = ranked[0]

        # CBAC layer scope check for chosen path
        layers = [p.layer for p in chosen]
        if agent_capability_token:
            try:
                needed = {LAYER_SCOPE[layer] for layer in layers if layer in LAYER_SCOPE}
                needed.add("scope:pipeline_manage")
                self._cbac.require_scopes(agent_capability_token, needed)
            except AuthorizationError as exc:
                return self._failed_plan(
                    goal=goal,
                    tenant_id=tenant_id,
                    agent_token_hash=agent_token_hash,
                    budget=ExecutionBudget(max_latency_ms=max_latency_ms, max_cost_units=budget_cost),
                    error_code=exc.code,
                    detail=exc.message,
                    unmet=exc.unmet,
                )

        steps = [
            {
                "step": i,
                "layer": p.layer,
                "port_id": p.id,
                "abi_version": p.provider.abi_version,
            }
            for i, p in enumerate(chosen)
        ]
        estimated = self._estimate_latency(chosen, optimization_preference)
        if estimated > max_latency_ms:
            return self._failed_plan(
                goal=goal,
                tenant_id=tenant_id,
                agent_token_hash=agent_token_hash,
                budget=ExecutionBudget(max_latency_ms=max_latency_ms, max_cost_units=budget_cost),
                error_code="BUDGET_EXCEEDED",
                detail=f"estimated_latency_ms {estimated} > {max_latency_ms}",
            )

        plan = self._governance.build_plan_shell(
            plan_id=f"plan_{uuid4().hex[:8]}",
            goal=goal,
            tenant_id=tenant_id,
            agent_token_hash=agent_token_hash,
            budget=ExecutionBudget(max_latency_ms=max_latency_ms, max_cost_units=budget_cost),
            steps=steps,
            estimated_latency_ms=estimated,
            executable=True,
        )
        return self._governance.store_plan(plan)

    def _search_paths(
        self,
        input_type: str,
        target_outputs: list[str],
        *,
        require_store: bool,
    ) -> list[list[PortObject]]:
        adj = self._graph.adjacency()
        starts = [
            p
            for p in self._registry.list_ports()
            if p.input.type == input_type or p.output.type == input_type
        ]
        # Prefer ports that consume the input type
        starts = [p for p in self._registry.list_ports() if p.input.type == input_type] or starts
        if not starts:
            return []

        target_set = set(target_outputs)
        found: list[list[PortObject]] = []

        for start in starts:
            queue: deque[list[str]] = deque([[start.id]])
            visited_paths = 0
            while queue and visited_paths < 5000:
                path_ids = queue.popleft()
                visited_paths += 1
                last = self._registry.get_port(path_ids[-1])
                outputs = {self._registry.get_port(pid).output.type for pid in path_ids}
                store_ok = (not require_store) or any(
                    self._registry.get_port(pid).layer == "L3" for pid in path_ids
                )
                if target_set.issubset(outputs) and store_ok:
                    found.append([self._registry.get_port(pid) for pid in path_ids])
                    continue
                for nxt in adj.get(last.id, []):
                    if nxt in path_ids:
                        continue
                    if len(path_ids) >= 12:
                        continue
                    queue.append([*path_ids, nxt])
        return found

    def _rank(
        self, paths: list[list[PortObject]], preference: str
    ) -> list[list[PortObject]]:
        def score(path: list[PortObject]) -> tuple[int, int]:
            latency = self._estimate_latency(path, preference)
            cost = self._governance.estimate_cost_units(path)
            if preference == "LOW_COST":
                return (cost, latency)
            if preference == "HIGH_ACCURACY":
                # Prefer longer semantic chains (more L2/L4 presence)
                accuracy = -sum(1 for p in path if p.layer in {"L2", "L4"})
                return (accuracy, latency)
            return (latency, cost)

        return sorted(paths, key=score)

    @staticmethod
    def _estimate_latency(path: list[PortObject], preference: str) -> int:
        base = {"L0": 2, "L1": 3, "L2": 20, "L3": 5, "L4": 15, "L5": 15, "L6": 10, "L7": 5}
        total = sum(base.get(p.layer, 5) for p in path)
        if preference == "LOW_LATENCY":
            # Prefer mock/local providers implicitly via shorter path ranking
            for p in path:
                if "Mock" in p.id or "Local" in p.id:
                    total -= 5
        return max(1, total)

    def _failed_plan(
        self,
        *,
        goal: str,
        tenant_id: str,
        agent_token_hash: str,
        budget: ExecutionBudget,
        error_code: str,
        detail: str,
        unmet: list[str] | None = None,
    ) -> ExecutionPlan:
        plan = self._governance.build_plan_shell(
            plan_id=f"plan_failed_{uuid4().hex[:6]}",
            goal=goal,
            tenant_id=tenant_id,
            agent_token_hash=agent_token_hash,
            budget=budget,
            steps=[],
            estimated_latency_ms=0,
            executable=False,
            error_code=error_code,
            detail=detail,
            unmet=unmet or [],
        )
        return self._governance.store_plan(plan)
