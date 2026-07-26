"""DI composition root — SensOS Runtime facade (no module singletons)."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nvs_mcp.abi.dispatch import LABIDispatcher
from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.adapters.hext_adapter import HEXTAdapter
from nvs_mcp.adapters.kernel_adapter import KernelAdapter
from nvs_mcp.adapters.observation_adapter import ObservationAdapter
from nvs_mcp.auth.cbac import CBACEngine
from nvs_mcp.auth.middleware import AuthorizationMiddleware
from nvs_mcp.auth.tokens import TokenSigner
from nvs_mcp.binding.binder import PipelineBinder
from nvs_mcp.distributed.remote_registry import RemoteRegistry
from nvs_mcp.distributed.transport import InProcessTransport
from nvs_mcp.events.bus import EventBus
from nvs_mcp.events.sse import SSEBridge
from nvs_mcp.events.types import EventType
from nvs_mcp.governance.engine import GovernanceEngine
from nvs_mcp.governance.quota import QuotaEngine
from nvs_mcp.graph.capability_graph import CapabilityGraph
from nvs_mcp.negotiation.engine import NegotiationEngine
from nvs_mcp.negotiation.models import NegotiationRequest
from nvs_mcp.observation.observer import PipelineObserver
from nvs_mcp.planning.planner import PipelinePlanner
from nvs_mcp.plugins.loader import PluginLoader
from nvs_mcp.ports.models import InvokeResult
from nvs_mcp.providers.factory import ProviderFactory, build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.orchestrator import RuntimeOrchestrator


@dataclass
class SensOSRuntime:
    """Reference SensOS Runtime — explicit layer separation via composition."""

    registry: PortRegistry
    providers: ProviderFactory
    orchestrator: RuntimeOrchestrator
    events: EventBus
    sse: SSEBridge
    cbac: CBACEngine
    auth: AuthorizationMiddleware
    governance: GovernanceEngine
    negotiation: NegotiationEngine
    graph: CapabilityGraph
    planner: PipelinePlanner
    binder: PipelineBinder
    observer: PipelineObserver
    plugins: PluginLoader
    remote_registry: RemoteRegistry
    transport: InProcessTransport
    signer: TokenSigner
    clock: Callable[[], int]

    # --- Phase 1 compatibility surface ---
    def discover_ports(self) -> dict[str, Any]:
        return self.orchestrator.discover_ports()

    def inspect_port(self, port_id: str) -> dict[str, Any]:
        return self.orchestrator.inspect_port(port_id)

    def health_check(self, port_id: str | None = None) -> dict[str, Any]:
        return self.orchestrator.health_check(port_id)

    async def invoke_port(self, port_id: str, payload: dict[str, Any]) -> InvokeResult:
        return await self.orchestrator.invoke_port(port_id, payload)

    # --- Phase 2 DLNP surface ---
    def negotiate_ports(self, request: dict[str, Any] | NegotiationRequest) -> dict[str, Any]:
        req = (
            request
            if isinstance(request, NegotiationRequest)
            else NegotiationRequest.model_validate(request)
        )
        return self.negotiation.negotiate_ports(req).model_dump(mode="json")

    def get_capability_graph(self) -> dict[str, Any]:
        return self.graph.get_capability_graph()

    def plan_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        plan = self.planner.plan_pipeline(
            goal=request["goal"],
            input_type=request.get("input_type", "L0_RawStream"),
            target_outputs=list(request.get("target_outputs") or []),
            optimization_preference=request.get("optimization_preference", "LOW_LATENCY"),
            constraints=request.get("constraints") or {},
            agent_capability_token=request.get("agent_capability_token"),
            max_cost_units=(request.get("constraints") or {}).get("max_cost_units"),
            max_latency_ms=(request.get("constraints") or {}).get("max_latency_ms"),
        )
        return {
            "plan_id": plan.id,
            "executable": plan.executable,
            "pipeline_steps": plan.topology_graph.get("steps") or [],
            "estimated_latency_ms": plan.estimated_latency_ms,
            "ttl_seconds": plan.ttl_seconds,
            "error_code": plan.error_code,
            "detail": plan.detail,
            "unmet_requirements": plan.unmet_requirements,
            "content_address": plan.content_address,
            "execution_plan": plan.to_hext(),
        }

    def bind_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.binder.bind_pipeline(
            plan_id=request["plan_id"],
            agent_capability_token=request["agent_capability_token"],
            execution_mode=request.get("execution_mode", "STREAMING"),
            max_concurrency=int(request.get("max_concurrency", 5)),
        )

    def unbind_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.binder.unbind_pipeline(
            pipeline_id=request["pipeline_id"],
            agent_capability_token=request["agent_capability_token"],
            reason=request.get("reason", "TASK_COMPLETED"),
        )

    def observe_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.observer.observe_pipeline(request["pipeline_id"])

    def cancel_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        result = self.governance.cancel_pipeline(
            raw_token=request["agent_capability_token"],
            pipeline_id=request["pipeline_id"],
            reason=request.get("reason", "CANCELLED"),
            detail=request.get("detail"),
        )
        self.binder.drop(request["pipeline_id"])
        self.events.publish(
            EventType.PIPELINE_FAILED,
            {
                "pipeline_id": request["pipeline_id"],
                "reason": request.get("reason", "CANCELLED"),
            },
        )
        return result


def build_sensos_runtime(
    *,
    registry: PortRegistry | None = None,
    providers: ProviderFactory | None = None,
    register_defaults: bool = True,
    plugin_dirs: list[Path] | None = None,
    signer_secret: bytes = b"nvs-mcp-reference-kms-secret",
    clock: Callable[[], int] | None = None,
    hekb: HEKBAdapter | None = None,
) -> SensOSRuntime:
    """Composition root — constructs all layers via Dependency Injection."""
    from nvs_mcp.runtime.bootstrap import default_ports

    clock = clock or time.time_ns
    registry = registry or PortRegistry()
    providers = providers or build_default_provider_factory()
    events = EventBus(clock=clock)
    sse = SSEBridge()
    events.attach_transport(sse)

    hext = HEXTAdapter()
    hekb = hekb or HEKBAdapter()
    kernel = KernelAdapter()
    observation = ObservationAdapter(hext=hext)
    dispatcher = LABIDispatcher()

    orchestrator = RuntimeOrchestrator(
        registry=registry,
        providers=providers,
        dispatcher=dispatcher,
        hext=hext,
        hekb=hekb,
        kernel=kernel,
        observation=observation,
    )

    signer = TokenSigner(signer_secret)
    cbac = CBACEngine(signer=signer, clock=clock)
    auth = AuthorizationMiddleware(cbac)
    quota = QuotaEngine()
    governance = GovernanceEngine(cbac=cbac, hekb=hekb, quota=quota, clock=clock)
    negotiation = NegotiationEngine(registry=registry, cbac=cbac, clock=clock)
    graph = CapabilityGraph(registry=registry, negotiation=negotiation)
    planner = PipelinePlanner(
        registry=registry, graph=graph, governance=governance, cbac=cbac
    )
    binder = PipelineBinder(governance=governance, cbac=cbac, events=events)
    observer = PipelineObserver(binder=binder, registry=registry)
    plugins = PluginLoader(
        registry=registry,
        providers=providers,
        events=events,
        plugin_dirs=plugin_dirs or [],
    )
    remote_registry = RemoteRegistry()
    transport = InProcessTransport()

    if register_defaults:
        for port in default_ports():
            registry.register_port(port)

    return SensOSRuntime(
        registry=registry,
        providers=providers,
        orchestrator=orchestrator,
        events=events,
        sse=sse,
        cbac=cbac,
        auth=auth,
        governance=governance,
        negotiation=negotiation,
        graph=graph,
        planner=planner,
        binder=binder,
        observer=observer,
        plugins=plugins,
        remote_registry=remote_registry,
        transport=transport,
        signer=signer,
        clock=clock,
    )
