# Runtime Architecture v3

NVS-MCP Phase 3 turns the Phase 2 DLNP runtime into a **production runtime foundation**
for RFC-NVS-0203 — without implementing Kernel, HEKB, or HEXT internals.

## Layering

```
Application / Agent / MCP Client
            │
            ▼
     SensOSRuntime (composition root)
            │
   ┌────────┼────────┬──────────┬────────────┐
   ▼        ▼        ▼          ▼            ▼
 Registry  Planner  Binding  Governance   Auth(CBAC)
   │        │        │          │            │
   └────────┴──── Graph ────────┴────────────┘
            │
   ┌────────┼────────────┬──────────────┐
   ▼        ▼            ▼              ▼
Distributed Session  Checkpoint     Metrics
 RemoteRegistry      HEKBAdapter    Observability
 Transport           RuntimeSession WebSocket/SSE
```

## What Phase 3 adds

| Area | Component | Notes |
| --- | --- | --- |
| 3.1 | `RemoteRegistry.register_remote/remove/list/heartbeat` | Runtime metadata + ports |
| 3.2 | `discover_remote_ports` | Local ∪ remote, no duplicates |
| 3.3 | Global DAG planner | `placement`: local / remote / hybrid |
| 3.4 | `invoke_remote` | Transport interface only |
| 3.5 | `RuntimeSession` | pause / resume / cancel |
| 3.6 | `CheckpointManager` | HEXT via HEKBAdapter |
| 3.7 | `WebSocketBridge` | EventBus transport adapter |
| 3.8 | `Ed25519Signer` | HMAC kept for tests |
| 3.9 | `RuntimeMetrics` | No Prometheus |
| 3.10 | `ObservabilityStore` | RFC-0204 draft queries |
| 3.11 | `RuntimeConfig` | YAML/JSON + env + DI |

## Non-goals (unchanged)

- No Kernel geometry / curvature / risk
- No HEKB daemon internals
- No HEXT core generation logic
- No hardcoded HTTP/gRPC/QUIC transports in Runtime Core
