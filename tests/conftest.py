"""Shared fixtures for NVS-MCP tests — deterministic, no external APIs."""

from __future__ import annotations

import pytest

from nvs_mcp.auth.tokens import ResourceLimits, issue_root_token
from nvs_mcp.providers.factory import build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.bootstrap import build_runtime

# Fixed clock in seconds for CBAC TTL comparisons
FIXED_NOW = 1_774_528_000


@pytest.fixture
def clock():
    return lambda: FIXED_NOW


@pytest.fixture
def registry() -> PortRegistry:
    return PortRegistry()


@pytest.fixture
def runtime(clock):
    return build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        register_defaults=True,
        clock=clock,
    )


@pytest.fixture
def capability_token(runtime):
    return issue_root_token(
        signer=runtime.signer,
        tenant_id="tenant_enterprise_alpha",
        agent_id="agent_llm_planner_09",
        scopes=[
            "scope:L0_read",
            "scope:L1_read",
            "scope:L2_execute",
            "scope:L3_write",
            "scope:L4_execute",
            "scope:pipeline_manage",
        ],
        ttl_expires_at=FIXED_NOW + 3600,
        nonce="c9a10bf881a2",
        resource_limits=ResourceLimits(max_cost_units=500, max_concurrency=10),
    )


@pytest.fixture
def limited_token(runtime):
    """Token without L4 — for CBAC denial tests."""
    return issue_root_token(
        signer=runtime.signer,
        tenant_id="tenant_enterprise_alpha",
        agent_id="agent_limited",
        scopes=[
            "scope:L0_read",
            "scope:L1_read",
            "scope:L2_execute",
            "scope:L3_write",
            "scope:pipeline_manage",
        ],
        ttl_expires_at=FIXED_NOW + 3600,
        nonce="limitednonce01",
        resource_limits=ResourceLimits(max_cost_units=50, max_concurrency=2),
    )
