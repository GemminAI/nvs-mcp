"""Bootstrap default L-Ports into the registry via DI-wired providers."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.auth.signer import Signer
from nvs_mcp.distributed.remote_registry import RemoteRegistry
from nvs_mcp.distributed.transport import DistributedTransport
from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef, PortStatus
from nvs_mcp.providers.factory import ProviderFactory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.composition import SensOSRuntime, build_sensos_runtime
from nvs_mcp.runtime.config import RuntimeConfig


def default_ports() -> list[PortObject]:
    return [
        PortObject(
            id="L0_Ingest",
            layer="L0",
            name="Multi-modal Ingest Port",
            input=PortIOContract(
                type="L0_RawStream",
                schema_uri="https://schema.nvs.io/v1/l0_raw_stream.json",
            ),
            output=PortIOContract(
                type="L0_RawPayload",
                schema_uri="https://schema.nvs.io/v1/l0_raw_payload.json",
            ),
            capabilities=["ingest", "stream_accept"],
            provider=PortProviderRef(implementation="local_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L1_Observation",
            layer="L1",
            name="Observation Object Port",
            input=PortIOContract(
                type="L0_RawPayload",
                schema_uri="https://schema.nvs.io/v1/l0_raw_payload.json",
            ),
            output=PortIOContract(
                type="L1_ObservationObject",
                schema_uri="https://schema.nvs.io/v1/l1_observation_object.json",
            ),
            capabilities=["observe", "attach_metadata"],
            provider=PortProviderRef(implementation="local_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L2_OpenAI",
            layer="L2",
            name="OpenAI Semantic Feature Extraction Port",
            input=PortIOContract(
                type="L1_ObservationObject",
                schema_uri="https://schema.nvs.io/v1/l1_observation_object.json",
            ),
            output=PortIOContract(
                type="L2_SemanticFeature",
                schema_uri="https://schema.nvs.io/v1/l2_semantic_feature.json",
            ),
            capabilities=["extract_semantic_features", "calculate_confidence"],
            provider=PortProviderRef(implementation="openai_gpt4o_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L2_Claude",
            layer="L2",
            name="Claude Semantic Feature Extraction Port",
            input=PortIOContract(
                type="L1_ObservationObject",
                schema_uri="https://schema.nvs.io/v1/l1_observation_object.json",
            ),
            output=PortIOContract(
                type="L2_SemanticFeature",
                schema_uri="https://schema.nvs.io/v1/l2_semantic_feature.json",
            ),
            capabilities=["extract_semantic_features", "calculate_confidence"],
            provider=PortProviderRef(implementation="claude_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L2_Gemini",
            layer="L2",
            name="Gemini Semantic Feature Extraction Port",
            input=PortIOContract(
                type="L1_ObservationObject",
                schema_uri="https://schema.nvs.io/v1/l1_observation_object.json",
            ),
            output=PortIOContract(
                type="L2_SemanticFeature",
                schema_uri="https://schema.nvs.io/v1/l2_semantic_feature.json",
            ),
            capabilities=["extract_semantic_features", "calculate_confidence"],
            provider=PortProviderRef(implementation="gemini_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L2_Local",
            layer="L2",
            name="Local Heuristic Semantic Port",
            input=PortIOContract(
                type="L1_ObservationObject",
                schema_uri="https://schema.nvs.io/v1/l1_observation_object.json",
            ),
            output=PortIOContract(
                type="L2_SemanticFeature",
                schema_uri="https://schema.nvs.io/v1/l2_semantic_feature.json",
            ),
            capabilities=["extract_semantic_features"],
            provider=PortProviderRef(implementation="local_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L2_Mock",
            layer="L2",
            name="Mock Semantic Annotator Port",
            input=PortIOContract(
                type="L1_ObservationObject",
                schema_uri="https://schema.nvs.io/v1/l1_observation_object.json",
            ),
            output=PortIOContract(
                type="L2_SemanticFeature",
                schema_uri="https://schema.nvs.io/v1/l2_semantic_feature.json",
            ),
            capabilities=["extract_semantic_features", "test"],
            provider=PortProviderRef(implementation="mock_adapter"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L3_HEKB",
            layer="L3",
            name="HEXT Canonicalization & HEKB Store Port",
            input=PortIOContract(
                type="L2_SemanticFeature",
                schema_uri="https://schema.nvs.io/v1/l2_semantic_feature.json",
            ),
            output=PortIOContract(
                type="L3_HEXTObject",
                schema_uri="https://schema.nvs.io/v1/l3_hext_object.json",
            ),
            capabilities=["canonicalize", "content_address_hash", "store"],
            provider=PortProviderRef(implementation="local_adapter", abi_version="v1.0-hekb"),
            status=PortStatus.READY,
        ),
        PortObject(
            id="L4_Kernel",
            layer="L4",
            name="NVS-Kernel Geometry Port (delegated)",
            input=PortIOContract(
                type="L3_HEXTObject",
                schema_uri="https://schema.nvs.io/v1/l3_hext_object.json",
            ),
            output=PortIOContract(
                type="L4_GeometricState",
                schema_uri="https://schema.nvs.io/v1/l4_geometric_state.json",
            ),
            capabilities=["geometry_delegate"],
            provider=PortProviderRef(implementation="local_adapter", abi_version="v1.0-kernel"),
            status=PortStatus.READY,
        ),
    ]


def build_runtime(
    *,
    registry: PortRegistry | None = None,
    providers: ProviderFactory | None = None,
    register_defaults: bool | None = None,
    plugin_dirs: list[Path] | None = None,
    clock: Callable[[], int] | None = None,
    hekb: HEKBAdapter | None = None,
    transport: DistributedTransport | None = None,
    signer: Signer | None = None,
    remote_registry: RemoteRegistry | None = None,
    config: RuntimeConfig | dict[str, Any] | str | Path | None = None,
    apply_env: bool = True,
    signer_secret: bytes = b"nvs-mcp-reference-kms-secret",
) -> SensOSRuntime:
    """Build the SensOS Runtime (Phase 1–3) via DI composition root."""
    return build_sensos_runtime(
        registry=registry,
        providers=providers,
        register_defaults=register_defaults,
        plugin_dirs=plugin_dirs,
        clock=clock,
        hekb=hekb,
        transport=transport,
        signer=signer,
        remote_registry=remote_registry,
        config=config,
        apply_env=apply_env,
        signer_secret=signer_secret,
    )
