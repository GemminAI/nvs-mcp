"""Adapter layer tests."""

from __future__ import annotations

import pytest

from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.adapters.hext_adapter import HEXTAdapter
from nvs_mcp.adapters.kernel_adapter import KernelAdapter
from nvs_mcp.adapters.observation_adapter import ObservationAdapter


def test_hekb_adapter_put_get() -> None:
    hekb = HEKBAdapter()
    object_id = hekb.put_object({"type": "L2_SemanticFeature", "created_ns": 1, "payload": {"x": 1}})
    assert isinstance(object_id, str) and len(object_id) >= 16
    assert hekb.health()["healthy"] is True


@pytest.mark.asyncio
async def test_observation_adapter_fallback() -> None:
    obs = ObservationAdapter(hext=HEXTAdapter(), base_url="http://127.0.0.1:1")
    result = await obs.observe({"raw_data": "hello", "source": "t"})
    assert result["type"] == "L1_ObservationObject"


@pytest.mark.asyncio
async def test_kernel_adapter_defers_when_offline() -> None:
    kernel = KernelAdapter(base_url="http://127.0.0.1:1")
    result = await kernel.compute_geometry({"type": "L3_HEXTObject"})
    assert result["type"] == "L4_GeometricState"
    assert result["delegated"] is True
