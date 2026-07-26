# Phase 2 — Runtime Architecture Diagram

```
+----------------------------------------------------------------------------------+
|                         SensOS Runtime (SensOSRuntime)                           |
|  DI Composition Root — no module singletons / no static globals                  |
+----------------------------------------------------------------------------------+
| Registry | Negotiation | Planning | Binding | Execution | Observation            |
| Governance | Authorization (CBAC) | Transport | Event Bus | Plugin Loader        |
+----------------------------------------------------------------------------------+
        |            |              |               |                |
        v            v              v               v                v
   PortRegistry  Negotiation   PipelinePlanner  PipelineBinder  RuntimeOrchestrator
                 Engine                         PipelineObserver
        |            |              |               |
        v            v              v               v
  CapabilityGraph <── ABI/Schema edges ──> ExecutionPlan (HEXT) ──HEKBAdapter──> HEKB
        |
        +── PluginLoader (hot load/unload)
        +── EventBus ──SSEBridge──> SSE clients (WebSocket-ready)
        +── CBACEngine / GovernanceEngine / QuotaEngine
        +── Distributed: RemoteRegistry / VirtualPortProxy / Transport I/F
```

## Layer Separation

| Layer | Package | Responsibility |
|---|---|---|
| Registry | `registry/` | Port lifecycle |
| Negotiation | `negotiation/` | ABI/schema/transport/capability match |
| Planning | `planning/` | Capability Graph search |
| Binding | `binding/` | Pipeline handles / context / state |
| Execution | `runtime/orchestrator` | Port invoke via L-ABI |
| Observation | `observation/` | Metrics |
| Governance | `governance/` | Budget, quota, cancel, audit |
| Authorization | `auth/` | CBAC tokens / scopes / tenants |
| Transport | `abi/`, `distributed/transport` | Swappable transports |
| Adapters | `adapters/` | HEXT / HEKB / Kernel / Observation |
