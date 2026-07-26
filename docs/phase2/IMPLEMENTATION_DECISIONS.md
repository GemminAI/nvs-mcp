# Implementation Decisions — Phase 2

1. **Incremental extension, not rewrite** — Phase 1 Port Registry / Orchestrator / Adapters retained; `SensOSRuntime` facade composes new DLNP layers.
2. **DI composition root** — `build_sensos_runtime()` wires all services; MCP uses `create_mcp_server(runtime)` (no module singleton runtime).
3. **Capability Graph over port lists** — planner searches negotiated edges only; no hardcoded pipelines.
4. **ExecutionPlan as HEXT** — stored via HEKBAdapter; raw capability tokens never persisted.
5. **CBAC reference crypto** — HMAC-SHA256 signer for deterministic tests; interface allows Ed25519/KMS swap in Phase 3.
6. **SSE first** — `SSEBridge` attached to EventBus; WebSocket is a future transport sharing the same bus.
7. **Distributed = interfaces only** — `DistributedTransport` / `VirtualPortProxy` / `RemoteRegistry` keep network I/O out of Runtime Core.
8. **Adapters remain the only boundary** to HEXT / HEKB / Kernel / Observation — no duplicated geometry, store, or schema engines.
