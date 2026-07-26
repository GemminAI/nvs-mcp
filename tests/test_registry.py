"""Port Registry tests."""

from __future__ import annotations

import pytest

from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef, PortStatus
from nvs_mcp.registry.port_registry import PortRegistry, PortRegistryError


def _port(port_id: str = "L2_Mock") -> PortObject:
    return PortObject(
        id=port_id,
        layer="L2",
        input=PortIOContract(type="L1_ObservationObject"),
        output=PortIOContract(type="L2_SemanticFeature"),
        capabilities=["test"],
        provider=PortProviderRef(implementation="mock_adapter"),
    )


def test_register_list_get(registry: PortRegistry) -> None:
    registry.register_port(_port())
    assert len(registry.list_ports()) == 1
    assert registry.get_port("L2_Mock").status == PortStatus.READY


def test_unregister_and_missing(registry: PortRegistry) -> None:
    registry.register_port(_port())
    registry.unregister_port("L2_Mock")
    with pytest.raises(PortRegistryError):
        registry.get_port("L2_Mock")


def test_health_check(registry: PortRegistry) -> None:
    registry.register_port(_port())
    single = registry.health_check("L2_Mock")
    assert single["healthy"] is True
    all_health = registry.health_check()
    assert all_health["total"] == 1
