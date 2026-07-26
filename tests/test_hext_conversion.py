"""HEXT conversion / adapter tests."""

from __future__ import annotations

from nvs_mcp.adapters.hext_adapter import HEXTAdapter


def test_canonicalize_port() -> None:
    adapter = HEXTAdapter()
    port = adapter.canonicalize_port(
        {
            "type": "port",
            "id": "L2_Mock",
            "layer": "L2",
            "version": "1.0.0",
            "input": {"type": "L1_ObservationObject"},
            "output": {"type": "L2_SemanticFeature"},
            "capabilities": ["test"],
            "provider": {"implementation": "mock_adapter"},
            "status": "READY",
        }
    )
    assert port["type"] == "port"


def test_wrap_layer_output() -> None:
    adapter = HEXTAdapter()
    obj = adapter.wrap_layer_output(
        layer_type="L2_SemanticFeature",
        payload={"features": {"summary": "x"}},
        provenance={"port_id": "L2_Mock"},
    )
    assert obj["type"] == "L2_SemanticFeature"
    assert obj["labels"]["port_id"] == "L2_Mock"


def test_to_observation_projection() -> None:
    adapter = HEXTAdapter()
    obs = adapter.to_observation("sample text", source="test")
    assert obs["type"] == "L1_ObservationObject"
    assert obs["raw_data"] == "sample text"
