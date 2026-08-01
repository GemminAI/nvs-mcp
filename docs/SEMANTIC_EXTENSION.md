# RFC-MCP-001 SensOS Semantic Extension — Deliverable Matrix

**Reference Runtime**: `nvs-mcp`  
**Spec**: `RFCv3_draft/rfc/MCP/RFC-MCP-001.md`  
**Upstream MCP**: unchanged (transport / JSON-RPC / session / auth / prompts / sampling / lifecycle)

Status vocabulary: `PASS` | `PARTIAL` | `NOT IMPLEMENTED` | `PLANNED`

## Tools

| RFC Requirement | Implementation Module | Public MCP Tool | Underlying Runtime Service | Validation Status |
| --- | --- | --- | --- | --- |
| `hekb.query` | `adapters.hekb_adapter.query`, `runtime.composition.hekb_query`, `mcp.semantic` | `hekb.query` | `HEKBAdapter` (SDK/HTTP or offline blob index) | `PASS` (reference; offline shim marked) |
| `hekb.causal_graph` | `adapters.hekb_adapter.causal_graph`, `hekb_causal_graph`, `mcp.semantic` | `hekb.causal_graph` | `HEKBAdapter` | `PASS` (reference; offline projection) |
| `hekb.context_project` | `adapters.hekb_adapter.context_project`, `hekb_context_project`, `mcp.semantic` | `hekb.context_project` | `HEKBAdapter` | `PASS` (reference; offline projection) |
| `cal.negotiate` | `runtime.composition.cal_negotiate`, `mcp.semantic` | `cal.negotiate` | `SensOSRuntime.negotiate_ports` (DLNP) | `PASS` |
| `cal.get_descriptor` | `runtime.composition.cal_get_descriptor`, `mcp.semantic` | `cal.get_descriptor` | `discover_ports` / `inspect_port` / capability graph | `PASS` |
| `runtime.execute` | `adapters.kernel_adapter.execute_reflex`, `runtime_execute`, `mcp.semantic` | `runtime.execute` | Kernel HTTP `/execute` or `invoke_port` | `PASS` (Kernel deferred offline; port path OK) |
| `runtime.audit` | `runtime.composition.runtime_audit`, `mcp.semantic` | `runtime.audit` | `ObservabilityStore` timeline | `PASS` |
| `hext.observe` | `runtime.composition.hext_observe`, `mcp.semantic` | `hext.observe` | `ObservationAdapter.observe` | `PASS` |

## Resources

| RFC Requirement | Implementation Module | Public MCP Resource | Underlying Runtime Service | Validation Status |
| --- | --- | --- | --- | --- |
| `hekb://context/current` | `read_semantic_resource`, `mcp.server` | `hekb://context/current` | `hekb_context_project` | `PASS` |
| `hekb://causal/graph` | `read_semantic_resource`, `mcp.server` | `hekb://causal/graph` | `hekb_causal_graph` | `PASS` |
| `hekb://world/state` | `HEKBAdapter.world_state`, `read_semantic_resource` | `hekb://world/state` | `HEKBAdapter` | `PASS` (reference inventory) |
| `cal://descriptor/self` | `read_semantic_resource` | `cal://descriptor/self` | `cal_get_descriptor` | `PASS` |
| `runtime://audit/latest` | `read_semantic_resource` | `runtime://audit/latest` | `runtime_audit` | `PASS` |

## Compliance checklist

| Criterion | Result |
| --- | --- |
| Upstream MCP compliant | ✓ Tools + Resources via SDK handlers; no protocol redesign |
| RFC-MCP-001 compliant | ✓ All named tools/resources exposed |
| Runtime integration complete | ✓ Facades on `SensOSRuntime`; adapters only at boundaries |
| No duplicated business logic | ✓ CAL/audit/observe/execute wrap existing services |
| Existing tests pass | ✓ Full suite + `tests/test_semantic_mcp.py` |

## Design notes

- Existing port tools (`discover_ports`, `negotiate_ports`, …) remain for backward compatibility.
- HEKB / Kernel engines are **not** reimplemented; offline modes return clearly marked shims or `DEFERRED`.
- Semantic tool names use RFC dotted form (`hekb.query`); handlers live in `nvs_mcp.mcp.semantic`.
