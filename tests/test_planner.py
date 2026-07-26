"""Pipeline planner tests — graph search, no hardcoded routes."""

from __future__ import annotations


def test_plan_pipeline_success(runtime, capability_token) -> None:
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
    assert plan["executable"] is True
    steps = plan["pipeline_steps"]
    assert steps[0]["layer"] == "L0"
    assert any(s["layer"] == "L3" for s in steps)
    assert any(s["layer"] == "L4" for s in steps)
    assert plan["execution_plan"]["type"] == "execution_plan"
    assert plan["content_address"]
    # raw token must not appear in stored plan
    assert "cap_tok_" not in str(plan["execution_plan"])


def test_plan_pipeline_denies_missing_l4_scope(runtime, limited_token) -> None:
    plan = runtime.plan_pipeline(
        {
            "agent_capability_token": limited_token,
            "goal": "GEOMETRY",
            "input_type": "L0_RawStream",
            "target_outputs": ["L4_GeometricState"],
            "optimization_preference": "LOW_LATENCY",
            "constraints": {
                "max_latency_ms": 500,
                "require_immutable_store": True,
                "max_cost_units": 40,
            },
        }
    )
    assert plan["executable"] is False
    assert plan["error_code"] == "INSUFFICIENT_CAPABILITY_SCOPE"
    assert "scope:L4_execute" in plan["unmet_requirements"]
