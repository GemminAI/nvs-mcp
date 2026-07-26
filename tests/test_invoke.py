"""Invoke / L-ABI dispatch tests."""

from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_invoke_mock_provider(runtime) -> None:
    result = await runtime.invoke_port(
        "L2_Mock",
        {
            "type": "L1_ObservationObject",
            "raw_data": "deploy the service and check logs",
            "source": "terminal",
        },
    )
    assert result.status == "OK"
    assert result.provider == "mock"
    assert result.output["type"] == "L2_SemanticFeature"
    assert result.hext is not None
    assert result.hekb_id is not None
    assert runtime.registry.get_port("L2_Mock").status.value == "READY"


@pytest.mark.asyncio
async def test_invoke_upgrades_raw_to_l1(runtime) -> None:
    result = await runtime.invoke_port(
        "L2_Local",
        {"raw_data": "hello world", "source": "unit-test"},
    )
    assert result.status == "OK"
    assert result.input["type"] == "L1_ObservationObject"
