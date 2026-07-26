"""Phase 3.7–3.10 — WebSocket, Ed25519, metrics, observability."""

from __future__ import annotations

import pytest

from nvs_mcp.auth import Ed25519Signer, issue_root_token
from nvs_mcp.events import EventType, WebSocketBridge
from nvs_mcp.providers.factory import build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.bootstrap import build_runtime

FIXED_SEED = bytes(range(32))


def test_ed25519_sign_verify_rotation() -> None:
    signer = Ed25519Signer(seed=FIXED_SEED, key_id="k1")
    sig = signer.sign(b"hello")
    assert signer.verify(b"hello", sig) is True
    assert signer.verify(b"other", sig) is False

    rotated = signer.rotation(new_key_id="k2", seed=bytes([1] * 32))
    assert rotated["key_id"] == "k2"
    # Old signatures still verify via retired keys
    assert signer.verify(b"hello", sig) is True
    new_sig = signer.sign(b"hello")
    assert signer.verify(b"hello", new_sig) is True


def test_ed25519_issues_cbac_token(clock) -> None:
    signer = Ed25519Signer(seed=FIXED_SEED, key_id="ed25519_root_v1")
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        register_defaults=True,
        clock=clock,
        signer=signer,
    )
    token = issue_root_token(
        signer=rt.signer,
        tenant_id="t1",
        agent_id="a1",
        scopes=["scope:L2_execute", "scope:pipeline_manage"],
        ttl_expires_at=1_774_528_000 + 3600,
        nonce="ed25519nonce01",
        signer_pubkey_id=signer.key_id,
    )
    payload = rt.cbac.verify_token(token)
    assert payload.tenant_id == "t1"


@pytest.mark.asyncio
async def test_websocket_bridge_receives_events(clock) -> None:
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        clock=clock,
    )
    assert isinstance(rt.websocket, WebSocketBridge)
    queue = rt.websocket.open_stream()
    rt.events.publish(EventType.TOPOLOGY_CHANGED, {"ok": True})
    event = queue.get_nowait()
    assert event.type == EventType.TOPOLOGY_CHANGED
    assert rt.websocket.frames()
    # SSE still attached
    assert rt.sse.name == "sse"


def test_metrics_and_observability(clock) -> None:
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        clock=clock,
    )
    token = issue_root_token(
        signer=rt.signer,
        tenant_id="tenant_enterprise_alpha",
        agent_id="agent_llm_planner_09",
        scopes=[
            "scope:L0_read",
            "scope:L1_read",
            "scope:L2_execute",
            "scope:L3_write",
            "scope:L4_execute",
            "scope:pipeline_manage",
        ],
        ttl_expires_at=1_774_528_000 + 3600,
        nonce="metricsnonce01",
    )
    plan = rt.plan_pipeline(
        {
            "goal": "observe metrics",
            "input_type": "L1_ObservationObject",
            "target_outputs": ["L2_SemanticFeature"],
            "agent_capability_token": token,
            "constraints": {"max_latency_ms": 200},
        }
    )
    assert plan["executable"]
    bound = rt.bind_pipeline(
        {"plan_id": plan["plan_id"], "agent_capability_token": token}
    )
    snap = rt.runtime_metrics()
    assert snap["pipeline_count"] == 1
    assert snap["planner_latency"]["count"] >= 1

    obs = rt.query_observability({"kind": "statistics"})
    assert obs["statistics"]["pipelines"] >= 1
    timeline = rt.query_observability(
        {"kind": "timeline", "pipeline_id": bound["pipeline_id"]}
    )
    assert timeline["timeline"]
