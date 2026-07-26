"""DI composition root — SensOS Runtime facade (no module singletons)."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nvs_mcp.abi.dispatch import LABIDispatcher
from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.adapters.hext_adapter import HEXTAdapter
from nvs_mcp.adapters.kernel_adapter import KernelAdapter
from nvs_mcp.adapters.observation_adapter import ObservationAdapter
from nvs_mcp.auth.cbac import CBACEngine
from nvs_mcp.auth.ed25519 import Ed25519Signer
from nvs_mcp.auth.middleware import AuthorizationMiddleware
from nvs_mcp.auth.signer import Signer
from nvs_mcp.auth.tokens import TokenSigner
from nvs_mcp.binding.binder import PipelineBinder
from nvs_mcp.checkpoint.manager import CheckpointManager
from nvs_mcp.distributed.remote_port import RemotePort
from nvs_mcp.distributed.remote_registry import RemoteRegistry
from nvs_mcp.distributed.transport import (
    BudgetContext,
    DistributedTransport,
    InMemoryTransport,
)
from nvs_mcp.distributed.virtual_proxy import VirtualPortProxy
from nvs_mcp.events.bus import EventBus
from nvs_mcp.events.sse import SSEBridge
from nvs_mcp.events.types import EventType
from nvs_mcp.events.websocket import WebSocketBridge
from nvs_mcp.governance.engine import GovernanceEngine
from nvs_mcp.governance.quota import QuotaEngine
from nvs_mcp.graph.capability_graph import CapabilityGraph
from nvs_mcp.metrics.runtime_metrics import RuntimeMetrics
from nvs_mcp.negotiation.engine import NegotiationEngine
from nvs_mcp.negotiation.models import NegotiationRequest
from nvs_mcp.observability.store import ObservabilityStore
from nvs_mcp.observation.observer import PipelineObserver
from nvs_mcp.planning.planner import PipelinePlanner
from nvs_mcp.plugins.loader import PluginLoader
from nvs_mcp.ports.models import InvokeResult
from nvs_mcp.providers.factory import ProviderFactory, build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.config import RuntimeConfig, load_runtime_config
from nvs_mcp.runtime.orchestrator import RuntimeOrchestrator
from nvs_mcp.session.manager import SessionManager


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
    transport: DistributedTransport
    signer: Signer
    clock: Callable[[], int]
    sessions: SessionManager
    checkpoints: CheckpointManager
    metrics: RuntimeMetrics
    observability: ObservabilityStore
    websocket: WebSocketBridge | None = None
    config: RuntimeConfig = field(default_factory=RuntimeConfig)
    hekb: HEKBAdapter | None = None

    # --- Phase 1 compatibility surface ---
    def discover_ports(self) -> dict[str, Any]:
        return self.orchestrator.discover_ports()

    def inspect_port(self, port_id: str) -> dict[str, Any]:
        return self.orchestrator.inspect_port(port_id)

    def health_check(self, port_id: str | None = None) -> dict[str, Any]:
        return self.orchestrator.health_check(port_id)

    async def invoke_port(self, port_id: str, payload: dict[str, Any]) -> InvokeResult:
        t0 = self.clock()
        result = await self.orchestrator.invoke_port(port_id, payload)
        self.metrics.record_invoke_latency(_elapsed_ms(t0, self.clock()))
        return result

    # --- Phase 2 DLNP surface ---
    def negotiate_ports(self, request: dict[str, Any] | NegotiationRequest) -> dict[str, Any]:
        req = (
            request
            if isinstance(request, NegotiationRequest)
            else NegotiationRequest.model_validate(request)
        )
        t0 = self.clock()
        result = self.negotiation.negotiate_ports(req).model_dump(mode="json")
        self.metrics.record_negotiation_latency(_elapsed_ms(t0, self.clock()))
        self.observability.record_negotiation(
            {
                "source_port_id": req.source_port_id,
                "target_port_id": req.target_port_id,
                "status": result.get("status"),
            }
        )
        return result

    def get_capability_graph(self) -> dict[str, Any]:
        graph = self.graph.get_capability_graph()
        self.observability.record_topology(
            {
                "node_count": graph.get("node_count"),
                "edge_count": graph.get("edge_count"),
                "remote_node_count": graph.get("remote_node_count"),
            }
        )
        return graph

    def plan_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        t0 = self.clock()
        plan = self.planner.plan_pipeline(
            goal=request["goal"],
            input_type=request.get("input_type", "L0_RawStream"),
            target_outputs=list(request.get("target_outputs") or []),
            optimization_preference=request.get("optimization_preference", "LOW_LATENCY"),
            constraints=request.get("constraints") or {},
            agent_capability_token=request.get("agent_capability_token"),
            max_cost_units=(request.get("constraints") or {}).get("max_cost_units"),
            max_latency_ms=(request.get("constraints") or {}).get("max_latency_ms"),
            allow_remote=bool((request.get("constraints") or {}).get("allow_remote", True)),
        )
        self.metrics.record_planner_latency(_elapsed_ms(t0, self.clock()))
        placement = (plan.topology_graph or {}).get("placement", "local")
        return {
            "plan_id": plan.id,
            "executable": plan.executable,
            "pipeline_steps": plan.topology_graph.get("steps") or [],
            "placement": placement,
            "estimated_latency_ms": plan.estimated_latency_ms,
            "ttl_seconds": plan.ttl_seconds,
            "error_code": plan.error_code,
            "detail": plan.detail,
            "unmet_requirements": plan.unmet_requirements,
            "content_address": plan.content_address,
            "execution_plan": plan.to_hext(),
        }

    def bind_pipeline(self, request: dict[str, Any]) -> dict[str, Any]:
        t0 = self.clock()
        result = self.binder.bind_pipeline(
            plan_id=request["plan_id"],
            agent_capability_token=request["agent_capability_token"],
            execution_mode=request.get("execution_mode", "STREAMING"),
            max_concurrency=int(request.get("max_concurrency", 5)),
        )
        self.metrics.record_bind_latency(_elapsed_ms(t0, self.clock()))
        self.metrics.record_pipeline()
        session = self.sessions.create(
            pipeline_id=result.get("pipeline_id"),
            plan_id=request["plan_id"],
            total_steps=len(result.get("active_ports") or []),
        )
        result = dict(result)
        result["session_id"] = session.session_id
        self.observability.record_pipeline(
            {
                "pipeline_id": result.get("pipeline_id"),
                "session_id": session.session_id,
                "plan_id": request["plan_id"],
                "event": "bound",
            }
        )
        return result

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
        self.metrics.record_cancellation()
        if request.get("session_id"):
            try:
                self.sessions.cancel(request["session_id"], reason=request.get("reason", "CANCELLED"))
            except KeyError:
                pass
        self.events.publish(
            EventType.PIPELINE_FAILED,
            {
                "pipeline_id": request["pipeline_id"],
                "reason": request.get("reason", "CANCELLED"),
            },
        )
        self.observability.record_pipeline(
            {
                "pipeline_id": request["pipeline_id"],
                "session_id": request.get("session_id"),
                "event": "cancelled",
            }
        )
        return result

    # --- Phase 3 distributed / session / checkpoint / observability ---

    def register_remote(self, request: dict[str, Any]) -> dict[str, Any]:
        ports_raw = request.get("ports") or []
        ports = [
            p if isinstance(p, RemotePort) else RemotePort.model_validate(p) for p in ports_raw
        ]
        now = int(request.get("now_ns") or self.clock())
        record = self.remote_registry.register_remote(
            runtime_id=request["runtime_id"],
            endpoint=request["endpoint"],
            version=request.get("version", "0.3.0"),
            transport=request.get("transport", self.transport.name),
            capabilities=list(request.get("capabilities") or []),
            metadata=dict(request.get("metadata") or {}),
            ports=ports,
            now_ns=now,
            attestation_level=request.get("attestation_level", "LEVEL_1_ED25519"),
        )
        self.observability.record_topology(
            {"event": "register_remote", "runtime_id": request["runtime_id"]}
        )
        self.events.publish(
            EventType.TOPOLOGY_CHANGED,
            {"event": "register_remote", "runtime_id": request["runtime_id"]},
        )
        return record

    def remove_remote(self, runtime_id: str) -> dict[str, Any]:
        ok = self.remote_registry.remove_remote(runtime_id)
        if ok:
            self.events.publish(
                EventType.TOPOLOGY_CHANGED,
                {"event": "remove_remote", "runtime_id": runtime_id},
            )
        return {"runtime_id": runtime_id, "removed": ok}

    def list_remote(self) -> dict[str, Any]:
        return {"remotes": self.remote_registry.list_remote()}

    def heartbeat_remote(self, request: dict[str, Any]) -> dict[str, Any]:
        ports_raw = request.get("ports")
        ports = None
        if ports_raw is not None:
            ports = [
                p if isinstance(p, RemotePort) else RemotePort.model_validate(p)
                for p in ports_raw
            ]
        now = int(request.get("now_ns") or self.clock())
        ok = self.remote_registry.heartbeat(
            request["runtime_id"],
            now_ns=now,
            capabilities=request.get("capabilities"),
            ports=ports,
            metadata=request.get("metadata"),
        )
        return {"runtime_id": request["runtime_id"], "ok": ok}

    def discover_remote_ports(self) -> dict[str, Any]:
        """Merge local registry + remote registry without duplicate port ids."""
        local = self.discover_ports().get("available_ports") or []
        seen = {p["port_id"] for p in local}
        remote_ports = []
        for remote in self.remote_registry.list_remote_ports():
            if remote.port_id in seen:
                continue
            summary = remote.port.summary()
            summary["location"] = "remote"
            summary["remote_node_id"] = remote.remote_node_id
            summary["remote_endpoint"] = remote.remote_endpoint
            remote_ports.append(summary)
            seen.add(remote.port_id)
        for p in local:
            p.setdefault("location", "local")
        return {
            "available_ports": [*local, *remote_ports],
            "local_count": len(local),
            "remote_count": len(remote_ports),
        }

    async def invoke_remote(
        self,
        port_id: str,
        payload: dict[str, Any],
        *,
        budget: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        remote = self.remote_registry.get_remote_port(port_id)
        proxy = VirtualPortProxy(remote, self.transport)
        ctx = BudgetContext.model_validate(budget or {})
        self.metrics.record_remote_call()
        t0 = self.clock()
        result = await proxy.invoke_async(payload, budget=ctx)
        self.metrics.record_invoke_latency(_elapsed_ms(t0, self.clock()))
        self.observability.record_event(
            "remote_invoke",
            {
                "port_id": port_id,
                "remote_node_id": remote.remote_node_id,
                "status": result.get("status", "OK"),
            },
        )
        return result

    def create_session(self, request: dict[str, Any] | None = None) -> dict[str, Any]:
        request = request or {}
        session = self.sessions.create(
            pipeline_id=request.get("pipeline_id"),
            plan_id=request.get("plan_id"),
            total_steps=int(request.get("total_steps") or 0),
            detail=request.get("detail") or {},
        )
        return session.to_dict()

    def resume_session(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.sessions.resume(
            request["session_id"], checkpoint_id=request.get("checkpoint_id")
        )

    def pause_session(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.sessions.pause(request["session_id"])

    def cancel_session(self, request: dict[str, Any]) -> dict[str, Any]:
        self.metrics.record_cancellation()
        return self.sessions.cancel(
            request["session_id"], reason=request.get("reason", "CANCELLED")
        )

    def save_checkpoint(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.checkpoints.save_checkpoint(
            session_id=request["session_id"],
            pipeline_id=request.get("pipeline_id"),
            step=int(request.get("step") or 0),
            state=request.get("state") or {},
            labels=request.get("labels") or {},
        )

    def restore_checkpoint(self, checkpoint_id: str) -> dict[str, Any]:
        return self.checkpoints.restore_checkpoint(checkpoint_id)

    def list_checkpoints(self, request: dict[str, Any] | None = None) -> dict[str, Any]:
        request = request or {}
        return {
            "checkpoints": self.checkpoints.list_checkpoints(
                session_id=request.get("session_id")
            )
        }

    def runtime_metrics(self) -> dict[str, Any]:
        return self.metrics.snapshot()

    def query_observability(self, request: dict[str, Any] | None = None) -> dict[str, Any]:
        request = request or {}
        kind = request.get("kind", "statistics")
        if kind == "timeline":
            return {
                "timeline": self.observability.execution_timeline(
                    session_id=request.get("session_id"),
                    pipeline_id=request.get("pipeline_id"),
                    limit=int(request.get("limit") or 200),
                )
            }
        if kind == "negotiations":
            return {"negotiations": self.observability.negotiation_history()}
        if kind == "pipelines":
            return {"pipelines": self.observability.pipeline_history()}
        if kind == "topology":
            return {"topology": self.observability.topology_history()}
        return {
            "statistics": self.observability.runtime_statistics(self.metrics.snapshot())
        }


def build_sensos_runtime(
    *,
    registry: PortRegistry | None = None,
    providers: ProviderFactory | None = None,
    register_defaults: bool | None = None,
    plugin_dirs: list[Path] | None = None,
    signer_secret: bytes = b"nvs-mcp-reference-kms-secret",
    clock: Callable[[], int] | None = None,
    hekb: HEKBAdapter | None = None,
    transport: DistributedTransport | None = None,
    signer: Signer | None = None,
    remote_registry: RemoteRegistry | None = None,
    config: RuntimeConfig | dict[str, Any] | str | Path | None = None,
    apply_env: bool = True,
) -> SensOSRuntime:
    """Composition root — constructs all layers via Dependency Injection."""
    from nvs_mcp.runtime.bootstrap import default_ports

    cfg = load_runtime_config(config, apply_env=apply_env)
    clock = clock or time.time_ns
    registry = registry or PortRegistry()
    providers = providers or build_default_provider_factory()
    events = EventBus(clock=clock)
    sse = SSEBridge()
    events.attach_transport(sse)
    websocket: WebSocketBridge | None = None
    if cfg.enable_websocket:
        websocket = WebSocketBridge()
        events.attach_transport(websocket)

    hext = HEXTAdapter()
    if hekb is None:
        hekb = HEKBAdapter(base_url=cfg.hekb_url) if cfg.hekb_url else HEKBAdapter()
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

    if signer is None:
        signer = _build_signer(cfg, default_secret=signer_secret)
    cbac = CBACEngine(signer=signer, clock=clock)
    auth = AuthorizationMiddleware(cbac)
    quota = QuotaEngine()
    governance = GovernanceEngine(cbac=cbac, hekb=hekb, quota=quota, clock=clock)
    negotiation = NegotiationEngine(registry=registry, cbac=cbac, clock=clock)
    remote_registry = remote_registry or RemoteRegistry()
    graph = CapabilityGraph(
        registry=registry, negotiation=negotiation, remote_registry=remote_registry
    )
    planner = PipelinePlanner(graph=graph, governance=governance, cbac=cbac)
    binder = PipelineBinder(governance=governance, cbac=cbac, events=events)
    observer = PipelineObserver(binder=binder, registry=registry)
    dirs = plugin_dirs or [Path(p) for p in cfg.plugin_dirs]
    plugins = PluginLoader(
        registry=registry,
        providers=providers,
        events=events,
        plugin_dirs=dirs,
    )
    transport = transport or InMemoryTransport()
    sessions = SessionManager(clock=clock)
    checkpoints = CheckpointManager(store=hekb, clock=clock)
    metrics = RuntimeMetrics()
    observability = ObservabilityStore(clock=clock)

    should_register = cfg.register_defaults if register_defaults is None else register_defaults
    if should_register:
        for port in default_ports():
            registry.register_port(port)

    if dirs:
        plugins.load_all()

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
        sessions=sessions,
        checkpoints=checkpoints,
        metrics=metrics,
        observability=observability,
        websocket=websocket,
        config=cfg,
        hekb=hekb,
    )


def _build_signer(cfg: RuntimeConfig, *, default_secret: bytes) -> Signer:
    if cfg.signer == "ed25519":
        seed = None
        if cfg.ed25519_seed_hex:
            seed = bytes.fromhex(cfg.ed25519_seed_hex)
        return Ed25519Signer(seed=seed, key_id=cfg.ed25519_key_id)
    secret = cfg.signer_secret.encode("utf-8") if cfg.signer_secret else default_secret
    return TokenSigner(secret)


def _elapsed_ms(start: int, end: int) -> float:
    """Best-effort elapsed ms for ns or second clocks."""
    delta = end - start
    if delta <= 0:
        return 0.0
    if start > 10**12:  # nanoseconds
        return delta / 1_000_000.0
    return float(delta) * 1000.0
