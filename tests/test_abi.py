"""L-ABI JSON transport tests."""

from __future__ import annotations

from nvs_mcp.abi import JSONTransport, LABIPacket


def test_json_transport_roundtrip() -> None:
    transport = JSONTransport()
    packet = LABIPacket(hext_id="abc", timestamp_ns=1, payload={"x": 1}, meta={"t": "json"})
    wire = transport.encode(packet)
    decoded = transport.decode(wire)
    assert decoded.payload == {"x": 1}
    assert decoded.hext_id == "abc"
    assert transport.name == "json"
