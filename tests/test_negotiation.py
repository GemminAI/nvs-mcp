"""Negotiation engine tests (RFC-0201)."""

from __future__ import annotations


def test_negotiate_compatible(runtime) -> None:
    result = runtime.negotiate_ports(
        {
            "source_port_id": "L1_Observation",
            "target_port_id": "L2_Mock",
            "required_capabilities": ["extract_semantic_features"],
            "acceptable_abi_versions": ["v1.0-universal"],
        }
    )
    assert result["status"] == "NEGOTIATED"
    assert result["compatible_abi_version"]
    assert result["negotiation_id"]


def test_negotiate_incompatible_schema(runtime) -> None:
    result = runtime.negotiate_ports(
        {
            "source_port_id": "L0_Ingest",
            "target_port_id": "L2_Mock",
        }
    )
    assert result["status"] == "INCOMPATIBLE"


def test_negotiate_missing_capability(runtime) -> None:
    result = runtime.negotiate_ports(
        {
            "source_port_id": "L1_Observation",
            "target_port_id": "L2_Mock",
            "required_capabilities": ["nonexistent_capability"],
        }
    )
    assert result["status"] == "INCOMPATIBLE"
