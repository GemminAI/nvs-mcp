# NVS-MCP Architecture Traceability

**Role**: Reference Runtime alignment artifact (not a new RFC).  
**Canonical specs**: `RFCv3_draft/rfc/**`  
**Lifecycle SSOT**: `RFCv3_draft/SensOS RFC & Experiment Validation Matrix.tsv`  
**Reference runtime**: this repository (`nvs-mcp` v0.3.0 / package `1.2.0`)  
**Date**: 2026-08-01

## Rules applied

- Upstream MCP remains authoritative for transport, session, JSON-RPC, auth, capability negotiation.
- RFC-MCP-001 defines **SensOS semantic extensions only**.
- Runtime owns discovery / registry / ABI / MCP exposure; HEKB / HEXT / Kernel / Observation engines stay behind adapters.
- Status vocabulary for this document: `PASS` | `FAIL` | `PARTIAL` | `NOT IMPLEMENTED` | `PLANNED`.
- Unknown items are never assumed complete.

## Governance note (do not invent RFCs)

`docs/rfc.md` and Phase 2/3 compliance docs cite **RFC-NVS-0199 … 0204**.  
Those IDs are **implementation-local contracts** inside this repository.  
They are **not** present under canonical `RFCv3_draft/rfc/**` and are **not** registered in the Validation Matrix.

| Implementation-local ID | Topic | Closest canonical RFC(s) | Canonical status |
| --- | --- | --- | --- |
| RFC-NVS-0199 | CBAC / capability tokens | RFC-ARCH-001 (contracts); no dedicated CBAC RFC | Spec gap — local contract only |
| RFC-NVS-0200 | L-Port / L-ABI / MCP runtime tools | RFC-MCP-001 (Context Port); RFC-ARCH-001 | Spec gap — local contract only |
| RFC-NVS-0201 | DLNP / Capability Graph / Planner | RFC-CAL-003 (negotiation); RFC-CAL-001/002 | Spec gap — local contract only |
| RFC-NVS-0202 | Runtime Governance | none under `rfc/` | Spec gap — local contract only |
| RFC-NVS-0203 | Distributed Runtime | none under `rfc/` | Spec gap — local contract only |
| RFC-NVS-0204 | Observability (draft) | none under `rfc/` | Spec gap — local contract only |

**Next action (process, not expansion)**: promote validated local contracts via RFC Feedback into canonical RFCs, or explicitly remap behaviors onto existing CAL/CORE/MCP RFCs. Do not treat local IDs as Matrix-authoritative.

---

## Priority 1 — End-to-end Traceability Matrix

Format: RFC → Implementation Module → Public API / Tool → Experiment → Validation Status

| RFC (governing) | Implementation Module | Public API / Tool | Experiment | Validation Status |
| --- | --- | --- | --- | --- |
| RFC-MCP-001 | `mcp.server`, `mcp.semantic`, `runtime.composition` | `hekb.*` / `cal.*` / `runtime.*` / `hext.observe` + Resources | unit: `test_semantic_mcp.py` (`EXP-MCP-*` still missing) | `PASS` (Reference Implementation surface) |
| RFC-MCP-001 §4.1 HEKB tools | `adapters.hekb_adapter` | `hekb.query`, `hekb.causal_graph`, `hekb.context_project` | unit | `PASS` (offline shim / SDK delegate) |
| RFC-MCP-001 §4.2 CAL tools | `cal_negotiate`, `cal_get_descriptor` | `cal.negotiate`, `cal.get_descriptor` | unit; EXP-CAL-0001 external | `PASS` (wraps DLNP / descriptors) |
| RFC-MCP-001 §4.3 `runtime.execute` | `kernel_adapter.execute_reflex`, `runtime_execute` | `runtime.execute` | unit | `PASS` (Kernel deferred offline; port path OK) |
| RFC-MCP-001 §4.3 `runtime.audit` | `runtime_audit` | `runtime.audit` | unit | `PASS` |
| RFC-MCP-001 §4.3 `hext.observe` | `hext_observe` / `ObservationAdapter` | `hext.observe` | unit | `PASS` |
| RFC-MCP-001 §5 Resources | `read_semantic_resource`, `mcp.server` | `hekb://…`, `cal://…`, `runtime://…` | unit | `PASS` |
| RFC-ARCH-001 | `runtime.composition` (layer isolation via adapters) | whole runtime facade | N/A | `PARTIAL` — architecture followed; not a full taxonomy validator |
| RFC-CAL-001 | negotiation models / capability requests | `negotiate_ports` args | EXP-CAL-0001 | `PARTIAL` — runtime negotiation, not CAL Projection ABI |
| RFC-CAL-002 | port descriptors / inspect | `inspect_port`, capability graph nodes | EXP-CAL-0001 | `PARTIAL` — descriptors as L-Ports, not Self-HEXT CAL descriptor API |
| RFC-CAL-003 | `negotiation.engine` | `negotiate_ports` | EXP-CAL-0001 | `PARTIAL` — DLNP-style negotiation in runtime; CAL C-FFI path not here |
| RFC-CORE-001 | `adapters.kernel_adapter` | health / geometry forward only | EXP-CORE-0001 | `PARTIAL` — adapter boundary; geometry deferred when kernel absent |
| RFC-CORE-002 | `adapters.observation_adapter`, `observation.observer` | `observe_pipeline`, observation port invoke | EXP-CORE-0002 | `PARTIAL` — Observation ABI via adapter/fallback |
| RFC-HEXT-001 | `adapters.hext_adapter` | wrap/canonicalize port & layer objects | EXP-HEXT-0001 | `PARTIAL` — projection/fallback when SDK absent |
| RFC-HEKB-001 | `adapters.hekb_adapter` | checkpoint persistence, put_object | EXP-HEKB-0001 | `PARTIAL` — content-addressed adapter; not HEKB topology engine |
| RFC-HEKB-008 | *(none in runtime)* | — | EXP-HEKB-0002 | `NOT IMPLEMENTED` in nvs-mcp (belongs to HEKB impl) |
| RFC-HEKB-016 | *(none)* | — | N/A | `NOT IMPLEMENTED` |
| Local 0199 (non-canonical) | `auth.cbac`, `auth.tokens`, `auth.ed25519` | middleware on tools; scopes | unit tests only | `PASS` for HMAC+Ed25519 reference; KMS `PLANNED` |
| Local 0200 (non-canonical) | `ports`, `registry`, `abi` | `discover_ports`, `inspect_port`, `invoke_port`, `health_check` | unit tests / examples | `PASS` (reference) |
| Local 0201 (non-canonical) | `negotiation`, `graph`, `planning`, `binding`, `events` | `plan_pipeline`, `bind_pipeline`, `unbind_pipeline`, `observe_pipeline`, SSE/WS | unit tests / examples | `PASS` (reference); C-ABI callbacks `PLANNED` |
| Local 0202 (non-canonical) | `governance.engine`, `governance.quota` | `cancel_pipeline`, execution_plan outcomes | unit tests | `PARTIAL` — budget/quota/cancel; process isolation `PLANNED` |
| Local 0203 (non-canonical) | `distributed.*`, `session`, `checkpoint` | remote registry tools, sessions, checkpoints | unit tests (`InMemoryTransport`) | `PARTIAL` — transport-first foundation; QUIC/gRPC mesh `PLANNED` |
| Local 0204 (non-canonical) | `metrics`, `observability` | `runtime_metrics`, `query_observability` | unit tests | `PARTIAL` — in-process store; external telemetry `PLANNED` |

### Implemented components without dedicated canonical RFC

These are present in code and must remain traceable (local contract → future RFC Feedback):

| Component | Module | Public API | Governing artifact today |
| --- | --- | --- | --- |
| Port Registry | `registry.port_registry` | `discover_ports` | local 0200 + ARCH-001 ports |
| L-ABI JSON dispatch | `abi.json_transport`, `abi.dispatch` | `invoke_port` | local 0200 |
| Pipeline Planner | `planning.planner` | `plan_pipeline` | local 0201 |
| Pipeline Binding / Sessions | `binding.binder`, `session.manager` | `bind_pipeline`, session lifecycle | local 0201/0203 |
| Event Bus / SSE / WebSocket | `events.*` | SSE app / WS bridge | local 0201 |
| Plugin loader | `plugins.loader` | plugin ports into registry | local 0201 |
| Providers (mock/openai/claude/gemini/local) | `providers.*` | via invoke | runtime DI (not RFC surface) |

---

## Priority 2 — RFC-MCP-001 Semantic Extension Mapping

Upstream MCP primitives are out of scope. Mapping covers SensOS semantic extensions only.

### Tools

| Semantic Tool | Implementation Module | Provider / Adapter | Runtime Service | Status |
| --- | --- | --- | --- | --- |
| `hekb.query` | `mcp.semantic`, `hekb_adapter` | `HEKBAdapter` | `hekb_query` | `PASS` |
| `hekb.causal_graph` | `mcp.semantic`, `hekb_adapter` | `HEKBAdapter` | `hekb_causal_graph` | `PASS` |
| `hekb.context_project` | `mcp.semantic`, `hekb_adapter` | `HEKBAdapter` | `hekb_context_project` | `PASS` |
| `cal.negotiate` | `mcp.semantic` | L-Port registry | `cal_negotiate` → `negotiate_ports` | `PASS` |
| `cal.get_descriptor` | `mcp.semantic` | port HEXT / graph | `cal_get_descriptor` | `PASS` |
| `runtime.execute` | `mcp.semantic`, `kernel_adapter` | NVS-Kernel / ports | `runtime_execute` | `PASS` |
| `runtime.audit` | `mcp.semantic` | ObservabilityStore | `runtime_audit` | `PASS` |
| `hext.observe` | `mcp.semantic` | ObservationAdapter | `hext_observe` | `PASS` |
| Port tools (`discover_ports`, …) | `mcp.tools` | providers/adapters | `SensOSRuntime` | `PASS` (compat surface) |

### Resources

| Semantic Resource | Implementation Module | Provider / Adapter | Runtime Service | Status |
| --- | --- | --- | --- | --- |
| `hekb://context/current` | `mcp.server` | HEKBAdapter | `read_semantic_resource` | `PASS` |
| `hekb://causal/graph` | `mcp.server` | HEKBAdapter | `read_semantic_resource` | `PASS` |
| `hekb://world/state` | `mcp.server` | HEKBAdapter | `read_semantic_resource` | `PASS` |
| `cal://descriptor/self` | `mcp.server` | registry / graph | `read_semantic_resource` | `PASS` |
| `runtime://audit/latest` | `mcp.server` | ObservabilityStore | `read_semantic_resource` | `PASS` |

### Alignment stance (no redesign)

Do **not** rename or replace the existing port-oriented MCP tools solely to match RFC-MCP-001 names during Reference Implementation.  
Record the namespace gap for **RFC Feedback** after Experiment/Validation. Alias layer (optional) is a future experiment, not a new abstraction.

---

## Priority 3 — Runtime Capability Matrix

| Capability | RFC | Implementation | Experiment | Validation |
| --- | --- | --- | --- | --- |
| Discovery | RFC-MCP-001 / local 0200 | `orchestrator.discover_ports`, `registry` | unit + `examples/discover_ports.py` | `PASS` |
| Registry | local 0200; ARCH-001 ports | `registry.port_registry`, `plugins.loader` | unit | `PASS` |
| Negotiation | RFC-CAL-003; local 0201 | `negotiation.engine` | unit; EXP-CAL-0001 is external CAL | `PARTIAL` |
| Planning | local 0201 | `planning.planner` (local/remote/hybrid) | unit | `PASS` (reference) |
| Binding | local 0201 | `binding.binder` | unit + examples | `PASS` |
| Observation | RFC-CORE-002; RFC-MCP-001 `hext.observe` | `observation.*`, `ObservationAdapter` | unit; EXP-CORE-0002 external | `PARTIAL` |
| HEKB | RFC-HEKB-001; RFC-MCP-001 `hekb.*` | `HEKBAdapter` put/health/checkpoint | unit offline blob; EXP-HEKB-* external | `PARTIAL` |
| Geometry | RFC-CORE-001 | `KernelAdapter.compute_geometry` | deferred without kernel | `PARTIAL` / deferred |
| MCP | RFC-MCP-001 | `mcp.server` + tools | unit `test_mcp_server.py` | `PARTIAL` (semantic extensions incomplete) |
| Governance | local 0202 | `governance.engine`, `quota` | unit | `PARTIAL` |
| Checkpoint | local 0203; HEKB adapter | `checkpoint.manager` | unit + `examples/checkpoint.py` | `PASS` (reference / offline) |
| Session | local 0203 | `session.manager` | unit | `PASS` (reference) |
| Metrics | local 0204 | `metrics.runtime_metrics` | unit | `PASS` (in-process) |
| Observability | local 0204 | `observability.store` | unit | `PARTIAL` |
| Distributed Runtime | local 0203 | `distributed.*`, remote MCP tools | unit with `InMemoryTransport` | `PARTIAL` |
| CBAC / Auth | local 0199 | `auth.cbac`, `ed25519`, HMAC | unit | `PASS` (reference crypto) |
| Event Bus | local 0201 | `events.bus`, SSE, WebSocket | unit | `PASS` (reference) |

---

## Priority 4 — Validation Matrix update plan

Applied to `RFCv3_draft/SensOS RFC & Experiment Validation Matrix.tsv`:

| RFC_ID | Matrix Status | Validation_Level | Reference_Impl | Experiment | Notes |
| --- | --- | --- | --- | --- | --- |
| RFC-MCP-001 | Partially Implemented | Experimental | Partial (`nvs-mcp`) | Pending | Semantic tools/resources mostly missing; port runtime surface exists |

No silent `Complete` / `Validated` marks.  
`impl:nvs-mcp` in `REPOSITORY_GRAPH.tsv` updated to cite RFC-MCP-001 (primary) plus related layer RFCs.

---

## Explicit gaps (checklist)

1. `EXP-MCP-*` experiment campaign — still missing (unit coverage only)  
2. Canonical RFC files for runtime contracts 0199–0204 — missing under `rfc/`  
3. Production mesh / isolation / KMS / external telemetry — `PLANNED` (Phase 4)  
4. Live HEKB / Kernel backends — optional; offline/deferred paths are reference shims

## Recommended next lifecycle step

```
Reference Implementation (nvs-mcp)  ← current
        ↓
Experiment: EXP-MCP-0001 (map aliases + resource URIs without redesigning MCP)
        ↓
Validation Report
        ↓
RFC Feedback → RFC-MCP-001 (and/or promote local 0199–0204)
        ↓
Stable
```
