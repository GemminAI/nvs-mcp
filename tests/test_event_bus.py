"""Event bus / SSE bridge tests."""

from __future__ import annotations

import pytest

from nvs_mcp.events.types import EventType


def test_event_publish_history(runtime) -> None:
    evt = runtime.events.publish(
        EventType.TOPOLOGY_CHANGED,
        {"reason": "test"},
        tenant_id="t1",
    )
    assert evt.type == EventType.TOPOLOGY_CHANGED
    history = runtime.events.history()
    assert any(e.event_id == evt.event_id for e in history)


@pytest.mark.asyncio
async def test_sse_bridge_receives_events(runtime) -> None:
    queue = runtime.sse.open_stream()
    runtime.events.publish(EventType.PORT_REGISTERED, {"port_id": "L2_Mock"})
    # direct publish to bridge (EventBus may skip transport without running loop task flush)
    await runtime.sse.publish(
        runtime.events.publish(EventType.PORT_REGISTERED, {"port_id": "X"})
    )
    event = await queue.get()
    assert event.type == EventType.PORT_REGISTERED


def test_bind_emits_pipeline_events(runtime, capability_token) -> None:
    plan = runtime.plan_pipeline(
        {
            "agent_capability_token": capability_token,
            "goal": "G",
            "input_type": "L0_RawStream",
            "target_outputs": ["L3_HEXTObject"],
            "constraints": {"max_latency_ms": 200, "require_immutable_store": True},
        }
    )
    runtime.bind_pipeline(
        {"agent_capability_token": capability_token, "plan_id": plan["plan_id"]}
    )
    types = {e.type for e in runtime.events.history()}
    assert EventType.PIPELINE_BOUND in types
    assert EventType.PIPELINE_CREATED in types
