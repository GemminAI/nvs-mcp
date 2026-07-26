# NVS-MCP

A reference runtime for layer-oriented AI systems built around
L-Port/L-ABI, dynamic capability negotiation, and runtime orchestration.

NVS-MCP is the reference implementation of the runtime architecture
used by SensOS.

[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/GemminAI/nvs-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/GemminAI/nvs-mcp/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/badge/coverage-82%25-brightgreen.svg)](docs/phase2/TEST_REPORT.md)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

Repository: [github.com/GemminAI/nvs-mcp](https://github.com/GemminAI/nvs-mcp)

---

## Feature Matrix

| Feature | Status |
| --- | --- |
| L-Port ABI | ✅ |
| DLNP | ✅ |
| Capability Graph (local + remote) | ✅ |
| Planner (local / remote / hybrid) | ✅ |
| Event Bus (SSE + WebSocket) | ✅ |
| Governance | ✅ |
| CBAC (HMAC + Ed25519) | ✅ |
| Plugin Loader | ✅ |
| Distributed Runtime (transport-first) | ✅ |
| Sessions / Checkpoints / Metrics | ✅ |
| Production mesh (QUIC/gRPC) | 🚧 Phase 4 |

---

## Where NVS-MCP sits

```
Application
        │
        ▼
     NVS-MCP                 ← this repository (usable alone)
        │
        ├── HEXT Adapter     object standard
        ├── HEKB Adapter     immutable store
        └── Kernel Adapter   geometry / safety (optional)
                │
        Community adapters · Commercial SensOS stack
```

You do **not** need a live Kernel to try the runtime.
Examples and tests run offline with mock providers; Kernel/HEKB deepen the
stack when available.

Docs (Architecture / Tutorial / Examples / FAQ / RFC):
[`docs/index.md`](docs/index.md) · MkDocs site builds via `.github/workflows/docs.yml`
(enable GitHub Pages → **GitHub Actions** source once).

---

## 5-minute examples

```bash
pip install -e .
python examples/hello_runtime.py
python examples/discover_ports.py
python examples/build_pipeline.py
python examples/governance.py
python examples/plugin_example.py
python examples/remote_runtime.py
python examples/checkpoint.py
python examples/websocket_events.py
```

| Script | Learns |
| --- | --- |
| `hello_runtime.py` | Boot + READY ports |
| `discover_ports.py` | Discover / inspect / graph |
| `build_pipeline.py` | Plan → bind → observe → unbind |
| `governance.py` | CBAC audit + cancel |
| `plugin_example.py` | Hot-load / unload |
| `remote_runtime.py` | Remote Registry + invoke_remote |
| `checkpoint.py` | Session + checkpoint HEXT |
| `websocket_events.py` | WebSocketBridge (SSE unchanged) |

Guide: [`examples/README.md`](examples/README.md)

---

## Design Philosophy

Traditional operating systems expose POSIX system calls.

NVS-MCP exposes runtime layer interfaces (L-Port/L-ABI).

The relationship is analogous:

```
POSIX
    ↓
Operating System

L-Port / L-ABI
    ↓
AI Runtime
```

The goal is a stable invoke boundary for AI pipelines—so providers
(OpenAI, Claude, local models, FPGA, …) can be swapped without rewriting
downstream layers—similar to how POSIX stabilizes the syscall boundary
across operating systems.

---

## Overview

NVS-MCP implements a **runtime layer** for AI systems: discovery, negotiation,
planning, binding, execution orchestration, observation, authorization, and
governance. Layers are first-class **L-Ports** with an explicit **L-ABI**.

It is used by **SensOS**, but the runtime contracts stand on their own.

### Problems it addresses

| Problem | Approach in NVS-MCP |
| --- | --- |
| Static tool lists that do not describe pipeline stages | **Layer Port (L-Port)** discovery and inspection |
| Vendor-locked model adapters with incompatible I/O | **L-ABI** — fixed invoke contract, swappable transport |
| Hardcoded workflows | **Capability Graph** search and dynamic planning |
| Unbounded agent execution | **Runtime Governance** (budget, quota, cancel, audit) |
| Role-only access control | **CBAC** (capability tokens, scopes, tenant isolation) |

### How this differs from a traditional MCP server

| | Traditional MCP | NVS-MCP |
| --- | --- | --- |
| Primary unit | Tool / resource | **L-Port** (runtime layer interface) |
| Discovery | Tool catalog | **Layer Discovery** + Capability Graph |
| Compatibility | Ad hoc schemas | **L-ABI** negotiation (ABI, schema, transport, capabilities) |
| Planning | External / none | **Pipeline Planner** over the graph |
| Authorization | Often host-level | **CBAC** on plan / bind / cancel |
| Persistence of plans | Optional | **HEXT `execution_plan`** via HEKB adapter |

Traditional MCP **exposes tools**.  
NVS-MCP **exposes runtime layers** and orchestrates them under RFC-defined contracts.

NVS-MCP does **not** reimplement HEXT, HEKB, or NVS-Kernel. Those remain external systems reached through adapters.

---

## Architecture

```mermaid
graph TD
  A[Application / Agent]
  B[NVS-MCP Runtime]
  C[L-Port Runtime]
  D[HEXT]
  E[HEKB]
  F[NVS-Kernel]
  G[Observation Runtime]

  A --> B
  B --> C
  C --> D
  C --> E
  C --> F
  C --> G
```

ASCII view of the same boundary:

```
Application / Agent (MCP Client)
            │
            ▼
     ┌──────────────┐
     │ NVS-MCP      │  discovery · negotiation · planning · binding
     │ Runtime      │  execution orchestration · observation
     │              │  CBAC · governance · events
     └──────┬───────┘
            │ L-Port / L-ABI
            ▼
     ┌──────────────┐
     │ L-Port       │  Port Registry · Providers · Plugin Loader
     │ Runtime      │
     └──────┬───────┘
            │ adapters (no core reimplementation)
    ┌───────┼───────┬────────────┐
    ▼       ▼       ▼            ▼
  HEXT    HEKB   NVS-Kernel   Observation
 (object) (store) (geometry)   Runtime
```

| Component | Responsibility | In this repo |
| --- | --- | --- |
| **NVS-MCP Runtime** | Layer discovery, L-ABI dispatch, DLNP, CBAC, governance, MCP exposure | Implemented |
| **HEXT** | Self-describing object standard (`type: port`, `execution_plan`, …) | Via `HEXTAdapter` |
| **HEKB** | Immutable content-addressed store | Via `HEKBAdapter` |
| **NVS-Kernel** | Meaning geometry / belief / risk / safety computation | Via `KernelAdapter` (delegated; not implemented here) |

---

## Key Features

| Feature | Description | Status |
| --- | --- | --- |
| **L-Port / L-ABI** | Ports as HEXT objects; JSON transport for invoke | Implemented |
| **Dynamic Layer Negotiation (DLNP)** | ABI, schema, transport, capability, version matching | Implemented |
| **Capability Graph** | DAG of ports (nodes) and compatible L-ABI edges | Implemented |
| **Pipeline Planner** | Graph search from goal + constraints (no hardcoded routes) | Implemented |
| **Runtime Governance** | Budget, quota, admission, cancel, audit objects | Implemented |
| **CBAC** | Capability tokens, scopes, tenant checks, hash-only audit | Implemented (HMAC + Ed25519Signer) |
| **Event Bus** | Runtime events with SSE + WebSocket bridges | Implemented |
| **Distributed Runtime** | RemoteRegistry, global planner, invoke_remote, sessions, checkpoints | Implemented (transport-first; InMemoryTransport) |
| **Metrics / Observability** | RuntimeMetrics + RFC-0204 draft query store | Implemented |
| **Adapter Architecture** | HEXT / HEKB / Kernel / Observation boundaries | Implemented |
| **Plugin Loader** | Hot load / unload of L-Port plugins | Implemented |

---

## Repository Layout

```
nvs-mcp/
├── src/nvs_mcp/
│   ├── runtime/        # Composition root, orchestrator, bootstrap
│   ├── ports/          # L-Port HEXT models and status
│   ├── registry/       # Port Registry
│   ├── abi/            # L-ABI packet, JSON transport, dispatcher
│   ├── providers/      # LayerProvider interface + DI factory
│   ├── adapters/       # HEXT / HEKB / Kernel / Observation adapters
│   ├── negotiation/    # negotiate_ports engine
│   ├── graph/          # Capability Graph
│   ├── planning/       # plan_pipeline
│   ├── binding/        # bind_pipeline / unbind_pipeline
│   ├── observation/    # observe_pipeline
│   ├── events/         # EventBus + SSE bridge
│   ├── auth/           # CBAC tokens, engine, middleware
│   ├── governance/     # Budget, quota, execution_plan audit
│   ├── plugins/        # Dynamic plugin loader
│   ├── distributed/    # RemotePort / proxy / remote registry / transport I/F
│   ├── mcp/            # MCP server (stdio) and tools
│   └── http/           # SSE streaming helpers
├── schemas/            # L-Port JSON schema
├── tests/              # Deterministic unit tests
├── examples/           # 5-minute offline demos
├── docs/               # Architecture notes and Phase 2 design docs
├── .github/workflows/  # CI (tests, ruff, coverage)
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

---

## Quick Start

Requirements: **Python 3.12+**

### Install

```bash
git clone git@github.com:GemminAI/nvs-mcp.git
cd nvs-mcp

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
```

### Test

```bash
pytest
# with coverage:
pytest --cov=nvs_mcp --cov-report=term
```

Tests are deterministic: fixed clock, mock providers, no live LLM or network dependencies.

### Run the MCP runtime (stdio)

```bash
python -m nvs_mcp
# or
nvs-mcp
```

### Docker

```bash
docker compose up --build
```

The default compose service boots the runtime and prints Layer Discovery output. For interactive MCP stdio:

```bash
docker compose run --rm nvs-mcp-stdio
```

---

## Example

Python API (same surface as MCP tools):

```python
from nvs_mcp.runtime import build_runtime
from nvs_mcp.auth import issue_root_token
from nvs_mcp.auth.tokens import ResourceLimits

runtime = build_runtime(clock=lambda: 1_774_528_000)

# 1) Layer Discovery
print(runtime.discover_ports())
# {"available_ports":[{"port_id":"L2_Mock","layer":"L2","status":"READY"}, ...]}

# 2) Issue a capability token (reference HMAC signer — for local/dev)
token = issue_root_token(
    signer=runtime.signer,
    tenant_id="tenant_demo",
    agent_id="agent_planner",
    scopes=[
        "scope:L0_read", "scope:L1_read", "scope:L2_execute",
        "scope:L3_write", "scope:L4_execute", "scope:pipeline_manage",
    ],
    ttl_expires_at=1_774_528_000 + 3600,
    nonce="demo-nonce",
    resource_limits=ResourceLimits(max_cost_units=500, max_concurrency=10),
)

# 3) Plan a pipeline by searching the Capability Graph
plan = runtime.plan_pipeline({
    "agent_capability_token": token,
    "goal": "INGEST_OBSERVE_ANNOTATE_AND_GEOMETRY",
    "input_type": "L0_RawStream",
    "target_outputs": ["L3_HEXTObject", "L4_GeometricState"],
    "optimization_preference": "LOW_LATENCY",
    "constraints": {"max_latency_ms": 200, "require_immutable_store": True},
})
assert plan["executable"]

# 4) Bind → observe → unbind
bound = runtime.bind_pipeline({
    "agent_capability_token": token,
    "plan_id": plan["plan_id"],
    "execution_mode": "STREAMING",
})
print(runtime.observe_pipeline({"pipeline_id": bound["pipeline_id"]}))
runtime.unbind_pipeline({
    "agent_capability_token": token,
    "pipeline_id": bound["pipeline_id"],
    "reason": "TASK_COMPLETED",
})
```

MCP tools exposed today:

| Tool | Role |
| --- | --- |
| `discover_ports` | List registered L-Ports |
| `inspect_port` | Return HEXT Port Object |
| `invoke_port` | Invoke via L-ABI |
| `health_check` | Registry / adapter health |
| `negotiate_ports` | Pairwise compatibility negotiation |
| `get_capability_graph` | Capability DAG |
| `plan_pipeline` | Build `execution_plan` |
| `bind_pipeline` / `unbind_pipeline` | Pipeline lifecycle |
| `observe_pipeline` | Latency / health / port state |
| `cancel_pipeline` | CBAC-checked cancellation |

Also see [`examples/invoke_mock_port.py`](examples/invoke_mock_port.py).

---

## Runtime Flow

```
Goal + Constraints + Capability Token
              │
              ▼
         Pipeline Planner
         (search Capability Graph)
              │
              ▼
         Negotiation / CBAC
         (ABI · schema · scopes · budget)
              │
              ▼
         Binding
         (pipeline handle · runtime context)
              │
              ▼
         Execution
         (L-ABI invoke · providers · adapters)
              │
              ▼
         Observation + Events
         (metrics · SSE event bus)
```

Governance may cancel execution and persist a `partial_execution_outcome` object through the HEKB adapter. Raw capability secrets are never stored; only token hashes appear on audit objects.

---

## RFCs

| RFC | Title | Role in NVS-MCP |
| --- | --- | --- |
| **RFC-NVS-0199** | Capability & Authorization Model (CBAC) | Tokens, scopes, tenant isolation, audit hash rules |
| **RFC-NVS-0200** | Model Context Protocol & Layer Port (L-Port) ABI | Port object, L-ABI, MCP tool surface |
| **RFC-NVS-0201** | Dynamic Layer Negotiation Protocol (DLNP) | Negotiate, plan, bind, observe, events |
| **RFC-NVS-0202** | Runtime Governance | Budgets, quota, cancel, `execution_plan` audit |
| **RFC-NVS-0203** | Distributed Runtime Protocol | Remote port / proxy / transport abstractions |

Design intent is also described in *NVS Architecture vs Industry Standards*
(POSIX paradigm for AI runtimes). NVS-MCP implements the **runtime** side of
that architecture; it does not replace HEXT, HEKB, or NVS-Kernel.

---

## Current Status

**Reference Runtime** · Version **1.1.0**

| | |
| --- | --- |
| Architecture | ✔ Stable |
| RFC-NVS-0199 (CBAC) | ✔ HMAC + Ed25519Signer (DI) |
| RFC-NVS-0200 (L-Port / L-ABI) | ✔ Implemented |
| RFC-NVS-0201 (DLNP) | ✔ SSE + WebSocketBridge |
| RFC-NVS-0202 (Governance) | ✔ Implemented |
| RFC-NVS-0203 (Distributed) | ✔ Remote registry / global plan / invoke_remote / sessions / checkpoints |
| RFC-NVS-0204 (Observability draft) | ✔ Queryable histories + metrics |
| Phase 1 + Phase 2 + Phase 3 | ✔ Complete (v0.3.0 foundation) |
| Production mesh transports | ⚠ Phase 4 |
| Multi-node mesh execution | 🚧 Not implemented |

### What works today

- Port Registry, Layer Discovery, inspect, invoke
- JSON L-ABI transport and dispatcher
- Provider DI (`Mock`, `Local`, API-backed providers with offline stubs)
- Adapters for HEXT / HEKB / Kernel / Observation (delegation; offline fallbacks for tests)
- DLNP: negotiate, Capability Graph, planner, bind/unbind, observe
- CBAC reference engine (suitable for tests/dev)
- Governance: execution plan HEXT, quota, cancel, partial outcomes
- Plugin hot load/unload
- Event bus + SSE bridge
- MCP stdio server and Docker compose bootstrap
- Deterministic test suite

### What is not done yet

- WebSocket event transport
- FlatBuffers / gRPC / C-ABI L-ABI transports
- Production Ed25519 + KMS node certificates
- Process / cgroup / WASM isolation hooks
- Live compose profile for external HEKB daemon, Observation Runtime, and Kernel
- Full QUIC/gRPC multi-node runtime mesh
- Hardware enclave attestation (SGX/SEV)

### Explicitly out of scope for this repository

| Concern | Owner |
| --- | --- |
| HEXT normative engine / XSD ownership | HEXT project |
| HEKB content store / hashing core | HEKB project |
| Geometry, curvature, risk, EMA, safety control | **NVS-Kernel** (delegated) |

Distributed packages in this repo provide **interfaces and in-process test doubles**.
They are **not** a production multi-node runtime.

---

## Design Principles

1. **Interface First** — Ports, providers, transports, and distributed I/O are defined as contracts before implementations.
2. **Runtime before Model** — Orchestration and ABI stability matter more than any single LLM vendor.
3. **HEXT as Universal Object** — Ports and execution plans are HEXT-shaped objects, not ad hoc JSON bags.
4. **Deterministic Runtime** — Tests and governance paths avoid non-deterministic external calls by default.
5. **Dependency Injection** — Composition root (`build_runtime` / `SensOSRuntime`); no module-level runtime singleton.
6. **Adapter Pattern** — External systems are never rewritten inside the runtime core.
7. **Separation of Concerns** — Registry, negotiation, planning, binding, execution, observation, governance, authorization, and transport are distinct packages.

---

## Relationship to Existing Technologies

| Technology | Typical role | Relation to NVS-MCP |
| --- | --- | --- |
| **Anthropic MCP** | Tool/resource protocol for agents | NVS-MCP **uses MCP as an exposure surface** and extends discovery from tools to **layers** |
| **ROS2** | Robotics nodes/topics | Similar discovery spirit; different domain and contracts |
| **Apache Beam** | Distributed data transforms | Complementary; can appear as providers behind L-Ports |
| **LangGraph** | LLM workflow graphs | Application-level graphs; NVS-MCP plans over a **runtime Capability Graph** |
| **POSIX** | OS syscall ABI | Analogy for L-Port/L-ABI as a common execution interface for AI runtimes |

NVS-MCP is a **runtime orchestration layer**. It is not a drop-in replacement for MCP, ROS2, Beam, or LangGraph; those systems can integrate as providers or clients.

---

## Contributing

Contributions should be **RFC-driven**: behavior changes that affect contracts belong with an RFC revision or an explicit design note under `docs/`.

### Expectations

- Prefer small, reviewable PRs
- Keep adapters thin; do not import Kernel/HEKB logic into the core
- Add deterministic tests for negotiation, planning, CBAC, governance, and plugins
- Do not add network-hard dependencies to unit tests
- Follow existing package boundaries (Interface First, DI)

### Local checks

```bash
pytest
ruff check src tests
```

Coding style: Python 3.12+, type hints, Ruff line length 100 (see `pyproject.toml`).

---

## Roadmap

| Phase | Focus | Status |
| --- | --- | --- |
| **Phase 1** | L-Port Registry, discover/inspect/invoke, adapters, MCP stdio, Docker | Done |
| **Phase 2** | DLNP, Capability Graph, CBAC, governance, plugins, event bus, distributed foundations | Done |
| **Phase 3** | Remote Registry, global planner, invoke_remote, sessions, checkpoints, WebSocket, Ed25519, metrics, observability, config bootstrap | Done (v0.3.0 foundation) |
| **Phase 4** | Production QUIC/gRPC mesh, isolation hooks, attestation levels, durable topology | Future |

Milestones are scoped to this runtime repository. Kernel geometry and HEKB storage remain separate projects.
See [`docs/phase3/`](docs/phase3/RUNTIME_ARCHITECTURE.md).

---

## License

Licensed under the **Apache License 2.0** (see `pyproject.toml` / repository `LICENSE` when published).

---

## Acknowledgements

- **SensOS** — AI runtime operating-system architecture that uses NVS-MCP
- **HEXT** — universal object standard
- **HEKB** — immutable content-addressed store
- **NVS-Kernel** — meaning physics / safety computation engine
- **RFC-NVS-0199 … 0203** — CBAC, L-Port/L-ABI, DLNP, Governance, Distributed Runtime

---

## Further Reading

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/L-PORT.md`](docs/L-PORT.md)
- [`docs/L-ABI.md`](docs/L-ABI.md)
- [`docs/phase2/`](docs/phase2/) — Phase 2 diagrams and compliance checklist
- [`docs/phase3/`](docs/phase3/RUNTIME_ARCHITECTURE.md) — Distributed runtime, sessions, checkpoints, metrics

---

NVS-MCP aims to provide a reusable runtime substrate
for AI systems in the same way POSIX provides a common
execution interface for operating systems.
