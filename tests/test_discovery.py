"""Layer Discovery tests."""

from __future__ import annotations


def test_discover_ports(runtime) -> None:
    result = runtime.discover_ports()
    assert "available_ports" in result
    ids = {p["port_id"] for p in result["available_ports"]}
    assert "L2_Mock" in ids
    assert "L2_OpenAI" in ids
    for item in result["available_ports"]:
        assert set(item) >= {"port_id", "layer", "status"}


def test_inspect_port_hext(runtime) -> None:
    port = runtime.inspect_port("L2_Mock")
    assert port["type"] == "port"
    assert port["id"] == "L2_Mock"
    assert port["layer"] == "L2"
    assert "input" in port and "output" in port
    assert "provider" in port and "capabilities" in port
