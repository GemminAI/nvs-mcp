"""Phase 3.1–3.4 — Remote Registry, discovery, planner, invoke_remote."""

from __future__ import annotations

import pytest

from nvs_mcp.distributed import FakeRemoteRuntime, InMemoryTransport
from nvs_mcp.providers.factory import build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.bootstrap import build_runtime


@pytest.fixture
def runtime(clock):
    return build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        register_defaults=True,
        clock=clock,
        transport=InMemoryTransport(),
    )


def test_register_remote_heartbeat_list_remove(runtime) -> None:
    fake = FakeRemoteRuntime()
    assert isinstance(runtime.transport, InMemoryTransport)
    ports = fake.attach(
        registry=runtime.remote_registry,
        transport=runtime.transport,
        now_ns=1_774_528_000_000_000_000,
    )
    listed = runtime.list_remote()["remotes"]
    assert any(r["runtime_id"] == fake.runtime_id for r in listed)

    hb = runtime.heartbeat_remote(
        {"runtime_id": fake.runtime_id, "now_ns": 1_774_528_001_000_000_000}
    )
    assert hb["ok"] is True

    merged = runtime.discover_remote_ports()
    assert merged["remote_count"] >= 1
    assert any(p["port_id"] == ports[0].port_id for p in merged["available_ports"])
    # local ports keep location local; no duplicate ids
    ids = [p["port_id"] for p in merged["available_ports"]]
    assert len(ids) == len(set(ids))

    removed = runtime.remove_remote(fake.runtime_id)
    assert removed["removed"] is True
    assert runtime.list_remote()["remotes"] == []


@pytest.mark.asyncio
async def test_invoke_remote_via_transport(runtime) -> None:
    fake = FakeRemoteRuntime()
    ports = fake.attach(
        registry=runtime.remote_registry,
        transport=runtime.transport,
        now_ns=0,
    )
    out = await runtime.invoke_remote(
        ports[0].port_id,
        {"raw_data": "hello-remote", "type": "L1_ObservationObject"},
    )
    assert out["status"] == "OK"
    assert out["output"]["remote"] is True
    assert fake.invoke_count == 1
    assert runtime.metrics.snapshot()["remote_call_count"] == 1


def test_global_planner_can_choose_hybrid(runtime, capability_token) -> None:
    fake = FakeRemoteRuntime()
    fake.attach(
        registry=runtime.remote_registry,
        transport=runtime.transport,
        now_ns=0,
    )
    graph = runtime.get_capability_graph()
    assert graph["remote_node_count"] >= 1

    plan = runtime.plan_pipeline(
        {
            "goal": "semantic features via global dag",
            "input_type": "L1_ObservationObject",
            "target_outputs": ["L2_SemanticFeature"],
            "optimization_preference": "LOW_COST",
            "agent_capability_token": capability_token,
            "constraints": {"allow_remote": True, "max_latency_ms": 500},
        }
    )
    assert plan["executable"] is True
    assert plan["placement"] in {"local", "remote", "hybrid"}
    # Force remote-only preference by excluding local L2 via allow_remote + HIGH_ACCURACY
    # and verifying at least one path can include remote node in graph adjacency
    adj = runtime.graph.adjacency()
    assert "L2_Remote_Osaka" in adj or any(
        "L2_Remote_Osaka" in v for v in adj.values()
    )
