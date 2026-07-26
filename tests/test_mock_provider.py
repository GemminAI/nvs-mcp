"""Mock provider unit tests."""

from __future__ import annotations

import pytest

from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef
from nvs_mcp.providers.mock import MockProvider


@pytest.mark.asyncio
async def test_mock_provider_invoke() -> None:
    provider = MockProvider()
    port = PortObject(
        id="L2_Mock",
        layer="L2",
        input=PortIOContract(type="L1_ObservationObject"),
        output=PortIOContract(type="L2_SemanticFeature"),
        capabilities=["test"],
        provider=PortProviderRef(implementation="mock_adapter"),
    )
    out = await provider.invoke({"raw_data": "alpha beta"}, port)
    assert out["provider"] == "mock"
    assert out["features"]["token_count"] == 2
