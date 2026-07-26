"""Governance tests (RFC-0202)."""

from __future__ import annotations


def test_cancel_pipeline_creates_partial_outcome(runtime, capability_token) -> None:
    plan = runtime.plan_pipeline(
        {
            "agent_capability_token": capability_token,
            "goal": "INGEST_OBSERVE_ANNOTATE_AND_GEOMETRY",
            "input_type": "L0_RawStream",
            "target_outputs": ["L3_HEXTObject", "L4_GeometricState"],
            "optimization_preference": "LOW_LATENCY",
            "constraints": {"max_latency_ms": 200, "require_immutable_store": True},
        }
    )
    bound = runtime.bind_pipeline(
        {
            "agent_capability_token": capability_token,
            "plan_id": plan["plan_id"],
        }
    )
    cancelled = runtime.cancel_pipeline(
        {
            "agent_capability_token": capability_token,
            "pipeline_id": bound["pipeline_id"],
            "reason": "BUDGET_EXCEEDED",
            "detail": "Execution time exceeded max_latency_ms",
        }
    )
    assert cancelled["status"] == "CANCELLED"
    assert cancelled["freed_resources"] is True
    assert cancelled["partial_outcome_hext_id"]


def test_execution_plan_audit_hash_only(runtime, capability_token) -> None:
    plan = runtime.plan_pipeline(
        {
            "agent_capability_token": capability_token,
            "goal": "STORE",
            "input_type": "L0_RawStream",
            "target_outputs": ["L3_HEXTObject"],
            "constraints": {"max_latency_ms": 200, "require_immutable_store": True},
        }
    )
    hext = plan["execution_plan"]
    assert hext["type"] == "execution_plan"
    assert hext["agent_token_hash"]
    assert "agent_capability_token" not in hext
