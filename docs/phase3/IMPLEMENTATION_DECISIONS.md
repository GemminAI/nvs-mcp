# Phase 3 Decision Log

1. **Extend RemoteRegistry, don't replace it** — keep `announce` / `register_remote_port` for Phase 2 tests; add `register_remote` / `heartbeat` / `list_remote` / `remove_remote`.

2. **Transport stays interface-first** — `InMemoryTransport` is the only concrete transport shipped; renamed from Phase 2 `InProcessTransport` with alias retained.

3. **Global DAG via CapabilityGraph** — remote ports project into the graph; local ids win on collision; remote edges use type+ABI compatibility without requiring remote NegotiationEngine round-trips.

4. **Planner placement annotation** — plans expose `placement` ∈ {local, remote, hybrid}; ranking still graph-search, no hardcoded routes.

5. **Sessions are orthogonal to binders** — `RuntimeSession` tracks lifecycle; binder still owns live handles.

6. **Checkpoints are HEXT through HEKBAdapter** — no HEKB internals; `MockCheckpointStore` for pure unit tests.

7. **WebSocket is an EventTransport** — EventBus API unchanged; SSE remains default.

8. **Ed25519 via cryptography** — HMAC `TokenSigner` remains default for deterministic tests; production selects Ed25519 through config/DI.

9. **Metrics without Prometheus** — simple in-process counters/latency samples.

10. **Config without globals** — `RuntimeConfig` + env overlays injected at composition root only.
