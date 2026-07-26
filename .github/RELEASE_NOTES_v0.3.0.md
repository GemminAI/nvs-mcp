## Overview

NVS-MCP **v0.3.0** completes the **Production Runtime Foundation**.

Phase 3 delivers a complete reference runtime architecture for layer-oriented AI systems while preserving backward compatibility with Phase 1 and Phase 2 public APIs.

This release is a **reference implementation** of the runtime architecture. It is **not** a production distributed mesh. Transport abstractions, in-memory doubles, and offline-deterministic tests are provided so the architecture can be evaluated without external services.

## Highlights

- **Remote Runtime Registry** — register, heartbeat, list, and remove remote runtimes
- **Global Capability Graph** — local + remote nodes without duplicate port IDs
- **Hybrid Planner** — graph search selects local, remote, or hybrid placement (no hardcoded routes)
- **Runtime Sessions** — pause / resume / cancel with progress tracking
- **Checkpoint API** — HEXT checkpoint payloads via HEKBAdapter
- **WebSocket Event Bridge** — EventBus transport adapter (SSE unchanged)
- **Ed25519 Capability Signer** — production signer with key id and rotation; HMAC retained for tests
- **Runtime Metrics** — pipeline / latency / remote / cancellation counters (no Prometheus dependency)
- **Runtime Observability** — RFC-0204 draft query surface (timeline, histories, statistics)
- **Configuration System** — `config.yaml` / JSON, environment variables, and DI at the composition root

## What's New

### Remote Runtime

- `register_remote()` / `remove_remote()` / `list_remote()` / `heartbeat()`
- `discover_remote_ports()` merges local and remote registries without duplicates
- Capability Graph projects remote ports into a **global DAG**
- Planner annotates `placement` as `local` | `remote` | `hybrid`
- `invoke_remote()` uses the `DistributedTransport` interface only
- Reference transport: `InMemoryTransport` (Phase 2 `InProcessTransport` alias retained)
- Test doubles: `FakeRemoteRuntime`

### Runtime Sessions

`RuntimeSession` / `SessionManager` maintain pipeline and execution state:

- `pause()`
- `resume()` (optional `checkpoint_id`)
- `cancel()`
- progress / step tracking

Binding a pipeline also creates a session and returns `session_id`.

### Checkpoint Management

- `CheckpointManager`: `save_checkpoint()` / `restore_checkpoint()` / `list_checkpoints()`
- Checkpoint payloads are HEXT objects (`type: checkpoint`)
- Persistence goes through **HEKBAdapter** (offline blob fallback in tests)
- `MockCheckpointStore` for deterministic unit tests

### Runtime Security

- `Ed25519Signer` with `sign()` / `verify()` / `rotation()` / `key_id`
- Retired keys remain verifiable after rotation
- HMAC `TokenSigner` remains the default for deterministic tests
- Select Ed25519 via DI or `config.signer=ed25519`

### Observability

RFC-NVS-0204 draft surface (`ObservabilityStore` + `RuntimeMetrics`):

- Execution timeline
- Negotiation / pipeline / topology history
- Runtime statistics (counts + metrics snapshot)
- MCP tools: `runtime_metrics`, `query_observability`

### Configuration

Production bootstrap without globals or singletons:

- `config.yaml` / JSON (`config.example.yaml`)
- Environment overlays (`NVS_MCP_*`, `HEKB_URL`)
- Dependency injection for transport, signer, HEKB, clock, plugin dirs

## Compatibility

- Phase 1 APIs remain compatible (`discover_ports`, `inspect_port`, `invoke_port`, …)
- Phase 2 APIs remain compatible (`negotiate_ports`, `plan_pipeline`, `bind_pipeline`, …)
- Existing Phase 1 / Phase 2 examples continue to work
- New examples: `remote_runtime.py`, `checkpoint.py`, `websocket_events.py`

## Test Status

| Metric | Value |
| --- | --- |
| Tests | **59 passed** |
| Coverage | **86.59%** |
| Mode | Deterministic, offline, fixed clock |
| External APIs | None required |

Doubles used in CI: `InMemoryTransport`, `FakeRemoteRuntime`, `MockCheckpointStore`.

## Repository Status

```
Application
    │
    ▼
NVS-MCP Runtime          ← this repository (reference runtime)
    │
    ▼
L-Port Runtime
    │
    ├── HEXT Adapter  → HEXT (independent project)
    ├── HEKB Adapter  → HEKB (independent project)
    └── Kernel Adapter → NVS-Kernel (independent project)
```

HEXT, HEKB, and NVS-Kernel remain **independent projects**. This repository orchestrates through adapters and does not reimplement their internals.

## RFC Coverage

| RFC | Topic | Status |
| --- | --- | --- |
| RFC-NVS-0199 | CBAC | Implemented (HMAC + Ed25519Signer; hardware KMS external) |
| RFC-NVS-0200 | L-Port / L-ABI | Implemented |
| RFC-NVS-0201 | DLNP + events | Implemented (SSE + WebSocketBridge) |
| RFC-NVS-0202 | Governance | Implemented (isolation hooks deferred) |
| RFC-NVS-0203 | Distributed Runtime | Implemented (transport-first foundation) |
| RFC-NVS-0204 | Observability | Draft implemented (in-process query store) |

## Known Limitations

Distributed runtime currently provides:

- transport abstractions
- in-memory transport for tests
- remote registry + remote discovery + remote invoke over the transport interface

**Not included in v0.3.0:**

- production mesh networking
- QUIC transport
- gRPC transport
- SGX / SEV attestation
- distributed checkpoint synchronization across nodes
- process / cgroup / WASM isolation

## Roadmap

### Phase 4 — Production Distributed Runtime

Expected work includes:

- production transports (QUIC / gRPC) behind `DistributedTransport`
- distributed mesh and runtime clustering
- stronger execution isolation
- remote attestation levels
- durable cross-node topology / checkpoint sync

See `docs/phase3/TODO_PHASE4.md`.

## Acknowledgements

- **SensOS** — AI runtime operating-system architecture that uses this reference runtime
- **HEXT** — universal object standard
- **HEKB** — immutable content-addressed store
- RFC contributors (RFC-NVS-0199 … 0204)
- Open-source community feedback and early adopters

---

NVS-MCP continues to evolve as the reference runtime implementation for layer-oriented AI systems. Future releases will focus on production-grade distributed execution while preserving the stable runtime architecture established in this release.
