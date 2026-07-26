# Architecture

## Positioning

NVS-MCP is the **runtime orchestration layer**. It is not the object store, not the geometry engine, and not a full multi-node fabric.

```
Application / Agent
        │
        ▼
     NVS-MCP
     (this repository)
        │
        ├── HEXT Adapter ──────► HEXT object standard
        ├── HEKB Adapter ──────► HEKB content store
        └── Kernel Adapter ────► NVS-Kernel (geometry / belief / risk)
                │
        Community integrations · Commercial SensOS deployments
```

| Layer | Role | Required to try NVS-MCP? |
| --- | --- | --- |
| NVS-MCP | Discovery, L-ABI, DLNP, CBAC, governance | **Yes** |
| HEXT | Object shape / schemas | Adapter projection is enough for demos |
| HEKB | Immutable persistence | Offline adapter fallback works in tests/examples |
| NVS-Kernel | Geometry / safety | **No** — KernelAdapter returns deferred results offline |

This avoids the misconception that “nothing works without the Kernel.”
The runtime is useful on its own; Kernel/HEKB deepen the stack when present.

## Runtime packages

```mermaid
graph TD
  A[Application] --> B[NVS-MCP Runtime]
  B --> C[L-Port Runtime]
  C --> D[HEXT]
  C --> E[HEKB]
  C --> F[NVS-Kernel]
  C --> G[Observation Runtime]
```

Internal separation (Clean Architecture style):

| Package | Concern |
| --- | --- |
| `registry` | Port lifecycle |
| `abi` | L-ABI packet + transports |
| `negotiation` | Compatibility handshake |
| `graph` | Capability DAG |
| `planning` | Goal → execution plan |
| `binding` | Pipeline handles |
| `observation` | Metrics |
| `auth` | CBAC |
| `governance` | Budget / quota / cancel / audit |
| `events` | Event bus + SSE |
| `plugins` | Hot load / unload |
| `distributed` | RemoteRegistry, Transport, invoke_remote |
| `session` | RuntimeSession pause/resume/cancel |
| `checkpoint` | HEXT checkpoints via HEKBAdapter |
| `metrics` | RuntimeMetrics (no Prometheus) |
| `observability` | RFC-0204 draft query store |
| `adapters` | External system boundaries |
| `mcp` | MCP exposure |

Phase 3 details: [`docs/phase3/`](../phase3/RUNTIME_ARCHITECTURE.md).

## Design philosophy (POSIX analogy)

```
POSIX          →  Operating System
L-Port / L-ABI →  AI Runtime
```

Details: [L-Port](../L-PORT.md), [L-ABI](../L-ABI.md), [Phase 2 architecture](../phase2/RUNTIME_ARCHITECTURE.md), [legacy architecture note](../ARCHITECTURE.md).
