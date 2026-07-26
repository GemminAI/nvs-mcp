# NVS-MCP

**Layer-Oriented Runtime for AI Systems**

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/GemminAI/nvs-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/GemminAI/nvs-mcp/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/badge/coverage-86.59%25-brightgreen.svg)](docs/phase3/TEST_REPORT.md)
[![Version](https://img.shields.io/badge/version-v0.3.0-informational.svg)](https://github.com/GemminAI/nvs-mcp/releases/tag/v0.3.0)

Repository: [github.com/GemminAI/nvs-mcp](https://github.com/GemminAI/nvs-mcp) · Release: [v0.3.0](https://github.com/GemminAI/nvs-mcp/releases/tag/v0.3.0)

---

## What is NVS-MCP?

NVS-MCP is an open-source **reference runtime** for layer-oriented AI systems. Rather than coupling applications directly to individual AI models, it introduces a stable runtime layer that enables heterogeneous providers to interoperate through a common execution architecture.

It provides:

- **Runtime orchestration** over discoverable L-Ports
- **Capability negotiation** (DLNP) and a searchable Capability Graph
- **Execution planning** and pipeline binding
- **Governance** and capability-based access control (CBAC)
- A **distributed runtime foundation** (transport-first remote registry and invoke)
- **Sessions**, **checkpoints**, **metrics**, and **observability**

NVS-MCP is **not** an LLM framework, agent framework, or workflow UI. It is a runtime substrate: applications and agents talk to the runtime; providers plug in behind a common port/ABI contract.

---

## Why?

Traditional stacks often wire applications directly to a single model API:

```
Application
    ↓
API
    ↓
LLM
```

NVS-MCP inserts a stable runtime between the application and providers:

```
Application
      ↓
Runtime
      ↓
Layer Providers
```

LLMs become **interchangeable runtime providers**, alongside other provider types:

| Provider kind | Examples |
| --- | --- |
| Language models | OpenAI, Claude, Gemini, local heuristics, mocks |
| Kernels | Geometry / safety engines (via adapter) |
| Retrieval / stores | Content-addressed knowledge backends (via adapter) |
| Simulators / sensors | Observation and ingest ports |
| External tools | Plugins loaded into the Port Registry |

The runtime owns discovery, negotiation, planning, binding, governance, and observation. Provider internals stay behind adapters.

---

## Architecture

```mermaid
graph TD
  App[Application / Agent / MCP Client] --> RT[NVS-MCP Runtime]
  RT --> LP[L-Port Runtime]
  LP --> REG[Port Registry]
  LP --> NEG[Negotiation / DLNP]
  LP --> CG[Capability Graph]
  LP --> PL[Pipeline Planner]
  LP --> BIND[Binding / Sessions]
  LP --> GOV[Governance / CBAC]
  LP --> DIST[Distributed / Transport]
  LP --> OBS[Metrics / Observability]
  LP --> P1[LLM Providers]
  LP --> P2[HEXT / HEKB Adapters]
  LP --> P3[Kernel Adapter]
  LP --> P4[Plugins / Tools]
```

Docs: [`docs/`](docs/index.md) · Phase 3 architecture: [`docs/phase3/`](docs/phase3/RUNTIME_ARCHITECTURE.md)

---

## Features

| Feature | Status |
| --- | --- |
| L-Port Runtime | Implemented |
| Dynamic Layer Negotiation (DLNP) | Implemented |
| Capability Graph (local + remote) | Implemented |
| Pipeline Planner (local / remote / hybrid) | Implemented |
| Runtime Sessions (pause / resume / cancel) | Implemented |
| Checkpoints (HEXT via HEKBAdapter) | Implemented |
| Remote Runtime Registry | Implemented |
| Distributed Runtime Foundation | Implemented (transport-first; in-memory transport for tests) |
| Event Bus (SSE) | Implemented |
| WebSocket Bridge | Implemented |
| Runtime Governance | Implemented |
| Capability-Based Access Control (CBAC) | Implemented (HMAC + Ed25519Signer) |
| Runtime Metrics | Implemented |
| Observability (RFC-0204 draft) | Implemented (in-process query store) |
| Ed25519 Signatures | Implemented |
| Production mesh (QUIC / gRPC) | Planned (Phase 4) |

---

## Repository Layout

```
nvs-mcp/
├── src/nvs_mcp/
│   ├── runtime/        # Composition root, bootstrap, config
│   ├── registry/       # Local Port Registry
│   ├── abi/            # L-ABI dispatch / JSON transport
│   ├── negotiation/    # DLNP
│   ├── graph/          # Capability Graph
│   ├── planning/       # Pipeline Planner
│   ├── binding/        # Pipeline bind / unbind
│   ├── session/        # Runtime sessions
│   ├── checkpoint/     # CheckpointManager
│   ├── governance/     # Budget, quota, cancel
│   ├── auth/           # CBAC, HMAC + Ed25519 signers
│   ├── distributed/    # Remote registry, transport, proxies
│   ├── events/         # EventBus, SSE, WebSocket
│   ├── metrics/        # RuntimeMetrics
│   ├── observability/  # RFC-0204 draft store
│   ├── providers/      # Interchangeable L2 providers
│   ├── adapters/       # HEXT / HEKB / Kernel / Observation
│   ├── plugins/        # Hot load / unload
│   └── mcp/            # MCP stdio server + tools
├── examples/           # Offline 5-minute demos
├── docs/               # Architecture, tutorial, Phase 2/3 notes
├── tests/              # Deterministic offline tests
├── config.example.yaml # Production bootstrap example
└── pyproject.toml
```

---

## Quick Start

Requires Python 3.12+.

```bash
git clone https://github.com/GemminAI/nvs-mcp.git
cd nvs-mcp
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest
```

Examples (offline; no API keys required):

```bash
python examples/hello_runtime.py
python examples/discover_ports.py
python examples/build_pipeline.py
python examples/governance.py
python examples/remote_runtime.py
python examples/checkpoint.py
python examples/websocket_events.py
```

See [`examples/README.md`](examples/README.md).

---

## Example Flow

```
discover_ports()
        ↓
   plan_pipeline()
        ↓
   bind_pipeline()
        ↓
   invoke_port() / invoke_remote()
        ↓
  observe_pipeline()
        ↓
  save_checkpoint() / restore_checkpoint()
```

Minimal Python sketch:

```python
from nvs_mcp.runtime import build_runtime

rt = build_runtime()
print(rt.discover_ports())

plan = rt.plan_pipeline({
    "goal": "extract semantic features",
    "input_type": "L1_ObservationObject",
    "target_outputs": ["L2_SemanticFeature"],
})
print(plan["plan_id"], plan.get("placement"))
```

MCP exposure is available via `nvs-mcp` (stdio). Tools include discovery, plan/bind/observe/cancel, remote registry, checkpoints, and metrics.

---

## Runtime Architecture

```
Application / Agent
        │
        ▼
   NVS-MCP Runtime
        │
        ▼
   L-Port Runtime
        │
        ▼
     Providers
  (LLM · store · kernel · plugin · remote)
```

Providers are interchangeable behind the same port contracts. Swapping `L2_Mock` for `L2_OpenAI`, or a local port for a remote port discovered through the Remote Registry, does not change the application-facing orchestration APIs.

Kernel geometry, HEKB storage internals, and HEXT core libraries are **not** implemented in this repository. They appear only through adapters when present; offline demos use mocks and deferred adapter modes.

---

## Relationship to SensOS

**NVS-MCP is an independent open-source runtime.** It can be used on its own for discovery, negotiation, planning, binding, governance, sessions, and transport-backed remote invoke.

**SensOS** is one platform architecture that *uses* this runtime model. Adopting NVS-MCP does **not** require adopting SensOS.

Companion projects (optional, separate repositories):

| Project | Role relative to NVS-MCP |
| --- | --- |
| **HEXT** | Object standard — projected via `HEXTAdapter` |
| **HEKB** | Immutable content store — via `HEKBAdapter` |
| **NVS-Kernel** | Geometry / safety computation — via `KernelAdapter` |

Community adapters and commercial SensOS deployments can both sit under the same runtime contracts.

---

## RFC Status

| RFC | Topic | Status in v0.3.0 |
| --- | --- | --- |
| RFC-NVS-0199 | CBAC | Implemented (HMAC + Ed25519Signer) |
| RFC-NVS-0200 | L-Port / L-ABI | Implemented |
| RFC-NVS-0201 | DLNP + events | Implemented (SSE + WebSocketBridge) |
| RFC-NVS-0202 | Governance | Implemented |
| RFC-NVS-0203 | Distributed Runtime | Implemented (transport-first foundation) |
| RFC-NVS-0204 | Observability | Draft implemented (in-process) |

Details: [`docs/phase3/RFC_COMPLIANCE.md`](docs/phase3/RFC_COMPLIANCE.md)

---

## Current Status

| Item | Value |
| --- | --- |
| **Current release** | **[v0.3.0](https://github.com/GemminAI/nvs-mcp/releases/tag/v0.3.0) — Production Runtime Foundation** |
| Tests | 59 passed |
| Coverage | 86.59% |
| Mode | Deterministic, offline, fixed clock |
| Maturity | Reference implementation — not a production distributed mesh |

What v0.3.0 includes: full Phase 1–3 runtime foundation (L-Port, DLNP, graph, planner, governance, CBAC, remote registry, sessions, checkpoints, metrics, observability, config bootstrap).

What it does **not** include: production QUIC/gRPC mesh, remote attestation hardware levels, or distributed checkpoint synchronization across a live cluster.

---

## Roadmap

Future work (no dates promised):

- Production transports (QUIC, gRPC) behind `DistributedTransport`
- Runtime clustering / distributed mesh
- Distributed checkpoint synchronization
- Remote attestation levels
- Stronger execution isolation
- Deeper optional Kernel / HEKB integrations

See [`docs/phase3/TODO_PHASE4.md`](docs/phase3/TODO_PHASE4.md).

---

## Contributing

Issues, RFC discussion, and pull requests are welcome.

1. Open an issue for bugs or design questions.
2. Keep changes focused; preserve public API compatibility unless discussed.
3. Tests must remain deterministic and offline (no live external APIs in CI).
4. Run `pytest` and `ruff check src tests` before submitting.

---

## License

Licensed under the **Apache License 2.0**. See [`LICENSE`](LICENSE).

---

NVS-MCP is the reference runtime implementation for layer-oriented AI systems. It provides a stable execution substrate that enables independent providers—including LLMs, knowledge systems, and future semantic kernels—to interoperate through a common runtime architecture.
