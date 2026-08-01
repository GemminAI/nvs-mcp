"""RFC-MCP-001 SensOS Semantic Extension tests."""

from __future__ import annotations

import json

import pytest
from pydantic import AnyUrl

from nvs_mcp.mcp.semantic import SEMANTIC_TOOL_HANDLERS, semantic_resource_list, semantic_tools
from nvs_mcp.mcp.server import create_mcp_server
from nvs_mcp.mcp.tools import TOOL_HANDLERS


def test_semantic_tools_registered() -> None:
    names = {t.name for t in semantic_tools()}
    assert names == {
        "hekb.query",
        "hekb.causal_graph",
        "hekb.context_project",
        "cal.negotiate",
        "cal.get_descriptor",
        "runtime.execute",
        "runtime.audit",
        "hext.observe",
    }
    assert names <= set(TOOL_HANDLERS)
    assert names <= set(SEMANTIC_TOOL_HANDLERS)


def test_semantic_resources_listed() -> None:
    uris = {str(r.uri) for r in semantic_resource_list()}
    assert uris == {
        "hekb://context/current",
        "hekb://causal/graph",
        "hekb://world/state",
        "cal://descriptor/self",
        "runtime://audit/latest",
    }


@pytest.mark.asyncio
async def test_phase_a_hekb_tools(runtime) -> None:
    hekb = runtime.hekb
    assert hekb is not None
    oid = hekb.put_object(
        {
            "type": "L3_HEXTObject",
            "labels": {"topic": "alpha"},
            "parent_id": "root",
            "payload": {"text": "semantic search target"},
        }
    )

    query = await TOOL_HANDLERS["hekb.query"](runtime, {"query": "semantic search", "limit": 5})
    assert query["semantic_tool"] == "hekb.query"
    assert query["count"] >= 1
    assert any(h["id"] == oid for h in query["hits"])

    graph = await TOOL_HANDLERS["hekb.causal_graph"](runtime, {"depth": 2})
    assert graph["semantic_tool"] == "hekb.causal_graph"
    assert any(e["to"] == oid for e in graph["edges"])

    projected = await TOOL_HANDLERS["hekb.context_project"](runtime, {"object_ids": [oid]})
    assert projected["semantic_tool"] == "hekb.context_project"
    assert projected["context"]["count"] == 1


@pytest.mark.asyncio
async def test_phase_b_cal_tools(runtime, capability_token) -> None:
    negotiated = await TOOL_HANDLERS["cal.negotiate"](
        runtime,
        {
            "intent": "extract features",
            "context": {"source_port_id": "L1_Observation", "target_port_id": "L2_Mock"},
            "agent_capability_token": capability_token,
        },
    )
    assert negotiated["semantic_tool"] == "cal.negotiate"
    assert negotiated["intent"] == "extract features"
    assert negotiated["status"] == "NEGOTIATED"

    descriptor = await TOOL_HANDLERS["cal.get_descriptor"](runtime, {})
    assert descriptor["type"] == "SelfHEXTDescriptor"
    assert descriptor["ports"]

    port_desc = await TOOL_HANDLERS["cal.get_descriptor"](runtime, {"port_id": "L2_Mock"})
    assert port_desc["port_id"] == "L2_Mock"
    assert port_desc["descriptor"]["type"] == "port"


@pytest.mark.asyncio
async def test_phase_c_observe_and_audit(runtime) -> None:
    observed = await TOOL_HANDLERS["hext.observe"](
        runtime, {"text": "observe me", "source": "test"}
    )
    assert observed["semantic_tool"] == "hext.observe"
    assert observed["observation"]["type"] == "L1_ObservationObject"

    audit = await TOOL_HANDLERS["runtime.audit"](runtime, {"limit": 20})
    assert audit["semantic_tool"] == "runtime.audit"
    assert audit["count"] >= 1
    assert audit["latest"] is not None


@pytest.mark.asyncio
async def test_phase_d_runtime_execute(runtime) -> None:
    deferred = await TOOL_HANDLERS["runtime.execute"](
        runtime, {"bytecode": [1, 2, 3], "context": {"goal": "test"}}
    )
    assert deferred["semantic_tool"] == "runtime.execute"
    assert deferred["delegated"] is True
    assert deferred["status"] == "DEFERRED"

    port_exec = await TOOL_HANDLERS["runtime.execute"](
        runtime,
        {
            "port_id": "L2_Mock",
            "payload": {"raw_data": "execute via port", "source": "test"},
        },
    )
    assert port_exec["mode"] == "port"
    assert port_exec["result"]["status"] == "OK"


@pytest.mark.asyncio
async def test_phase_e_semantic_resources(runtime) -> None:
    runtime.hekb.put_object({"type": "L3_HEXTObject", "payload": {"k": "world"}})
    await TOOL_HANDLERS["hext.observe"](runtime, {"text": "for audit"})

    server = create_mcp_server(runtime)
    assert server.name == "nvs-mcp"

    for uri in (
        "hekb://context/current",
        "hekb://causal/graph",
        "hekb://world/state",
        "cal://descriptor/self",
        "runtime://audit/latest",
    ):
        body = runtime.read_semantic_resource(uri)
        assert isinstance(body, dict)
        # Ensure JSON-serializable for MCP Resource text contents
        json.dumps(body, default=str)

    with pytest.raises(KeyError):
        runtime.read_semantic_resource("hekb://unknown")

    assert server.name == "nvs-mcp"
    assert str(AnyUrl("hekb://context/current")) == "hekb://context/current"
