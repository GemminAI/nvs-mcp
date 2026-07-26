"""Distributed runtime foundation tests (RFC-0203 abstractions)."""

from __future__ import annotations

import pytest

from nvs_mcp.distributed import (
    BudgetContext,
    InProcessTransport,
    NodeAnnounce,
    RemotePort,
    RemoteRegistry,
    VirtualPortProxy,
)
from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef


@pytest.mark.asyncio
async def test_virtual_port_proxy_uses_transport_only() -> None:
    transport = InProcessTransport()

    async def handler(packet, budget):
        return {"echo": packet["payload"], "budget": budget.max_latency_ms}

    transport.register_handler("inproc://node-b/l2", handler)
    port = PortObject(
        id="L2_Remote",
        layer="L2",
        input=PortIOContract(type="L1_ObservationObject"),
        output=PortIOContract(type="L2_SemanticFeature"),
        capabilities=["extract_semantic_features"],
        provider=PortProviderRef(implementation="mock_adapter"),
    )
    remote = RemotePort(
        port=port,
        remote_node_id="node_compute_osaka_02",
        remote_endpoint="inproc://node-b/l2",
        timeout_ms=100,
    )
    proxy = VirtualPortProxy(remote, transport)
    out = await proxy.invoke_async({"raw_data": "x"}, budget=BudgetContext(max_latency_ms=50))
    assert out["echo"]["raw_data"] == "x"
    assert out["budget"] == 50


def test_remote_registry_replay_protection() -> None:
    reg = RemoteRegistry(max_skew_ms=5000)
    now = 1_774_525_400_000_000_000
    ann = NodeAnnounce(
        node_id="node_edge_tokyo_01",
        attestation_level="LEVEL_1_ED25519",
        timestamp_ns=now,
        sequence_number=1,
        nonce="abc",
        active_ports=[{"port_id": "L0_Ingest", "abi_version": "v1.0-universal"}],
    )
    assert reg.announce(ann, now_ns=now) is True
    assert reg.announce(ann, now_ns=now) is False  # replay
