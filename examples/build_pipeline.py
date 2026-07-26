#!/usr/bin/env python3
"""Plan → bind → observe → unbind a pipeline (no external APIs).

Usage:
    python examples/build_pipeline.py
"""

from __future__ import annotations

from _common import dump, make_runtime, make_token


def main() -> None:
    runtime = make_runtime()
    token = make_token(runtime)

    print("=== plan_pipeline ===")
    plan = runtime.plan_pipeline(
        {
            "agent_capability_token": token,
            "goal": "INGEST_OBSERVE_ANNOTATE_AND_GEOMETRY",
            "input_type": "L0_RawStream",
            "target_outputs": ["L3_HEXTObject", "L4_GeometricState"],
            "optimization_preference": "LOW_LATENCY",
            "constraints": {
                "max_latency_ms": 200,
                "require_immutable_store": True,
            },
        }
    )
    print(f"  plan_id={plan['plan_id']}")
    print(f"  executable={plan['executable']}")
    for step in plan.get("pipeline_steps") or []:
        print(f"    step {step['step']}: {step['port_id']} ({step['layer']})")

    if not plan["executable"]:
        print(dump(plan))
        raise SystemExit(1)

    print("\n=== bind_pipeline ===")
    bound = runtime.bind_pipeline(
        {
            "agent_capability_token": token,
            "plan_id": plan["plan_id"],
            "execution_mode": "STREAMING",
        }
    )
    print(dump(bound))

    print("\n=== observe_pipeline ===")
    print(dump(runtime.observe_pipeline({"pipeline_id": bound["pipeline_id"]})))

    print("\n=== unbind_pipeline ===")
    print(
        dump(
            runtime.unbind_pipeline(
                {
                    "agent_capability_token": token,
                    "pipeline_id": bound["pipeline_id"],
                    "reason": "TASK_COMPLETED",
                }
            )
        )
    )
    print("Next: python examples/governance.py")


if __name__ == "__main__":
    main()
