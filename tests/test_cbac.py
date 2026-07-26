"""CBAC tests (RFC-0199)."""

from __future__ import annotations

import pytest

from nvs_mcp.auth.cbac import AuthorizationError
from nvs_mcp.auth.tokens import issue_root_token
from tests.conftest import FIXED_NOW


def test_token_verify_and_scope(runtime, capability_token) -> None:
    payload = runtime.cbac.verify_token(capability_token)
    assert payload.tenant_id == "tenant_enterprise_alpha"
    scopes = runtime.cbac.effective_scopes(payload)
    assert "scope:pipeline_manage" in scopes


def test_budget_cap_exceeded(runtime, capability_token) -> None:
    payload = runtime.cbac.verify_token(capability_token)
    with pytest.raises(AuthorizationError) as exc:
        runtime.cbac.check_budget_cap(payload, requested_cost=9999)
    assert exc.value.code == "ERR_CAPABILITY_LIMIT_EXCEEDED"


def test_revocation(runtime, capability_token) -> None:
    payload = runtime.cbac.verify_token(capability_token)
    runtime.cbac.revoke(payload.root_token_hash)
    with pytest.raises(AuthorizationError):
        runtime.cbac.verify_token(capability_token)


def test_unauthorized_bind_rejected(runtime) -> None:
    # plan without token scopes for L4 will be non-executable; binding executable=false fails
    plan = runtime.plan_pipeline(
        {
            "goal": "X",
            "input_type": "L0_RawStream",
            "target_outputs": ["L4_GeometricState"],
            "constraints": {"max_latency_ms": 500, "require_immutable_store": True},
        }
    )
    # anonymous path may still find a graph path but without token L4 check skipped
    # create a token with no pipeline_manage and try cancel matrix later
    tok = issue_root_token(
        signer=runtime.signer,
        tenant_id="other_tenant",
        agent_id="a",
        scopes=["scope:L0_read"],
        ttl_expires_at=FIXED_NOW + 100,
        nonce="n1",
    )
    if plan["executable"]:
        with pytest.raises(Exception):
            runtime.bind_pipeline(
                {"agent_capability_token": tok, "plan_id": plan["plan_id"]}
            )
