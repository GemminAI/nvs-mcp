#!/usr/bin/env python3
"""Show CBAC + governance: plan audit hash, cancel → partial outcome.

Usage:
    python examples/governance.py
"""

from __future__ import annotations

from _common import dump, make_runtime, make_token


def main() -> None:
    runtime = make_runtime()
    token = make_token(runtime)

    plan = runtime.plan_pipeline(
        {
            "agent_capability_token": token,
            "goal": "STORE_AND_GEOMETRY",
            "input_type": "L0_RawStream",
            "target_outputs": ["L3_HEXTObject", "L4_GeometricState"],
            "optimization_preference": "LOW_LATENCY",
            "constraints": {
                "max_latency_ms": 200,
                "require_immutable_store": True,
                "max_cost_units": 100,
            },
        }
    )
    assert plan["executable"], dump(plan)

    hext = plan["execution_plan"]
    print("=== execution_plan (HEXT audit object) ===")
    print(f"  type={hext['type']}")
    print(f"  id={hext['id']}")
    print(f"  tenant_id={hext['tenant_id']}")
    print(f"  agent_token_hash={hext['agent_token_hash'][:16]}…")
    print(f"  content_address={plan.get('content_address')}")
    print("  (raw capability token is NEVER stored)")

    bound = runtime.bind_pipeline(
        {
            "agent_capability_token": token,
            "plan_id": plan["plan_id"],
        }
    )
    print("\n=== cancel_pipeline (BUDGET_EXCEEDED demo) ===")
    cancelled = runtime.cancel_pipeline(
        {
            "agent_capability_token": token,
            "pipeline_id": bound["pipeline_id"],
            "reason": "BUDGET_EXCEEDED",
            "detail": "Example cancellation for governance demo",
        }
    )
    print(dump(cancelled))
    print("\nPartial outcome is stored via HEKBAdapter (offline blob or hekbd).")
    print("Next: python examples/plugin_example.py")


if __name__ == "__main__":
    main()
