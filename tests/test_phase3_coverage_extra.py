"""Extra Phase 3 coverage — config edges, MCP tools, observability kinds."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from nvs_mcp.auth import Ed25519Signer
from nvs_mcp.distributed import FakeRemoteRuntime, InMemoryTransport, RemotePort
from nvs_mcp.events import EventType
from nvs_mcp.mcp.server import create_mcp_server
from nvs_mcp.mcp.tools import TOOL_HANDLERS
from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef
from nvs_mcp.providers.factory import build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.bootstrap import build_runtime
from nvs_mcp.runtime.config import RuntimeConfig, load_runtime_config


def test_config_json_and_minimal_yaml(tmp_path: Path) -> None:
    jpath = tmp_path / "c.json"
    jpath.write_text(json.dumps({"runtime": {"signer": "hmac", "transport": "inmemory"}}))
    cfg = RuntimeConfig.from_file(jpath)
    assert cfg.signer == "hmac"

    ypath = tmp_path / "c.yaml"
    ypath.write_text(
        "runtime:\n  enable_websocket: false\n  plugin_dirs:\n    - a\n    - b\n",
        encoding="utf-8",
    )
    cfg2 = load_runtime_config(ypath, apply_env=False)
    assert cfg2.enable_websocket is False
    assert cfg2.plugin_dirs == ["a", "b"]


def test_remote_registry_heartbeat_replaces_ports(runtime_clock_transport) -> None:
    rt, transport = runtime_clock_transport
    fake = FakeRemoteRuntime()
    ports = fake.attach(registry=rt.remote_registry, transport=transport, now_ns=1)
    extra = RemotePort(
        port=PortObject(
            id="L2_Remote_Extra",
            layer="L2",
            input=PortIOContract(type="L1_ObservationObject"),
            output=PortIOContract(type="L2_SemanticFeature"),
            capabilities=["remote"],
            provider=PortProviderRef(implementation="mock_adapter"),
        ),
        remote_node_id=fake.runtime_id,
        remote_endpoint=fake.endpoint,
    )
    assert rt.heartbeat_remote(
        {
            "runtime_id": fake.runtime_id,
            "now_ns": 2,
            "ports": [p.model_dump(mode="json") for p in [*ports, extra]],
            "capabilities": ["remote_invoke"],
            "metadata": {"region": "osaka"},
        }
    )["ok"]
    ids = {p.port_id for p in rt.remote_registry.list_remote_ports()}
    assert "L2_Remote_Extra" in ids
    assert rt.remove_remote("missing")["removed"] is False


@pytest.mark.asyncio
async def test_websocket_encode_and_session_errors(clock) -> None:
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        clock=clock,
    )
    assert rt.websocket is not None
    q = rt.websocket.open_stream()
    rt.events.publish(EventType.TOKEN_REVOKED, {"x": 1})
    gen = rt.websocket.encode_stream(q)
    frame = await gen.__anext__()
    assert "runtime_event" in frame
    await gen.aclose()

    session = rt.create_session({"total_steps": 2})
    rt.sessions.update_progress(session["session_id"], current_step=2)
    with pytest.raises(ValueError):
        rt.resume_session({"session_id": session["session_id"]})
    sid = rt.create_session({})["session_id"]
    rt.cancel_session({"session_id": sid})
    with pytest.raises(ValueError):
        rt.resume_session({"session_id": sid})


@pytest.mark.asyncio
async def test_mcp_phase3_tools(clock) -> None:
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        clock=clock,
        transport=InMemoryTransport(),
    )
    fake = FakeRemoteRuntime()
    assert isinstance(rt.transport, InMemoryTransport)
    ports = fake.attach(registry=rt.remote_registry, transport=rt.transport, now_ns=0)

    assert await TOOL_HANDLERS["discover_remote_ports"](rt, {})
    assert await TOOL_HANDLERS["list_remote"](rt, {})
    assert await TOOL_HANDLERS["runtime_metrics"](rt, {})
    assert await TOOL_HANDLERS["query_observability"](rt, {"kind": "negotiations"})
    assert await TOOL_HANDLERS["query_observability"](rt, {"kind": "pipelines"})
    assert await TOOL_HANDLERS["query_observability"](rt, {"kind": "topology"})
    out = await TOOL_HANDLERS["invoke_remote"](
        rt, {"port_id": ports[0].port_id, "payload": {"raw_data": "x"}}
    )
    assert out["status"] == "OK"
    saved = await TOOL_HANDLERS["save_checkpoint"](
        rt, {"session_id": "sess_mcp", "step": 0, "state": {}}
    )
    restored = await TOOL_HANDLERS["restore_checkpoint"](
        rt, {"checkpoint_id": saved["checkpoint_id"]}
    )
    assert restored["hext"]["type"] == "checkpoint"

    server = create_mcp_server(rt)
    assert server.name == "nvs-mcp"


def test_ed25519_generate_and_export() -> None:
    signer = Ed25519Signer()
    seed = signer.export_private_seed()
    assert len(seed) == 32
    assert signer.key_history()


@pytest.fixture
def runtime_clock_transport(clock):
    transport = InMemoryTransport()
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        clock=clock,
        transport=transport,
    )
    return rt, transport
