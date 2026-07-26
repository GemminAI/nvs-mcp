"""Pipeline binding / unbinding tests."""

from __future__ import annotations


def test_bind_and_unbind(runtime, capability_token) -> None:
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
            "execution_mode": "STREAMING",
            "max_concurrency": 2,
        }
    )
    assert bound["status"] == "BOUND"
    assert bound["pipeline_id"].startswith("pipe_")

    observed = runtime.observe_pipeline({"pipeline_id": bound["pipeline_id"]})
    assert observed["execution_status"] == "BOUND"
    assert observed["health"]["total_ports"] >= 1

    unbound = runtime.unbind_pipeline(
        {
            "agent_capability_token": capability_token,
            "pipeline_id": bound["pipeline_id"],
            "reason": "TASK_COMPLETED",
        }
    )
    assert unbound["status"] == "UNBOUND"
    assert unbound["freed_resources"] is True
