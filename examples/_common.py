"""Shared helpers for examples — offline, deterministic, no API keys required."""

from __future__ import annotations

from nvs_mcp.auth import issue_root_token
from nvs_mcp.auth.tokens import ResourceLimits
from nvs_mcp.runtime import SensOSRuntime, build_runtime

# Fixed clock (seconds) so CBAC TTL checks are stable across runs.
FIXED_NOW = 1_774_528_000


def make_runtime() -> SensOSRuntime:
    return build_runtime(clock=lambda: FIXED_NOW)


def make_token(runtime: SensOSRuntime) -> str:
    return issue_root_token(
        signer=runtime.signer,
        tenant_id="tenant_demo",
        agent_id="agent_example",
        scopes=[
            "scope:L0_read",
            "scope:L1_read",
            "scope:L2_execute",
            "scope:L3_write",
            "scope:L4_execute",
            "scope:pipeline_manage",
        ],
        ttl_expires_at=FIXED_NOW + 3600,
        nonce="example-nonce-01",
        resource_limits=ResourceLimits(max_cost_units=500, max_concurrency=10),
    )


def dump(obj) -> str:
    import json

    if hasattr(obj, "model_dump"):
        obj = obj.model_dump(mode="json")
    return json.dumps(obj, indent=2, default=str)
