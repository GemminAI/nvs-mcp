# RFC Index

NVS-MCP is the **official Reference Runtime**. Canonical specs live under `RFCv3_draft/rfc/**`. Lifecycle status comes only from the Validation Matrix.

Full alignment matrices: **[TRACEABILITY.md](TRACEABILITY.md)** · Summary: **[ALIGNMENT.md](ALIGNMENT.md)**

## Canonical RFCs (governing)

| RFC | Title | In NVS-MCP |
| --- | --- | --- |
| RFC-MCP-001 (`RFCv3_draft/rfc/MCP/RFC-MCP-001.md`) | SensOS MCP Extension Protocol | Implemented as semantic tools/resources — see [SEMANTIC_EXTENSION.md](SEMANTIC_EXTENSION.md) |
| RFC-ARCH-001 | Architectural Taxonomy | Adapter-enforced layer isolation |
| RFC-CAL-001–003 | Capability / Negotiation | Overlap via `negotiate_ports` / descriptors (`PARTIAL`) |
| RFC-CORE-002 | Observation ABI | `ObservationAdapter` / `observe_pipeline` (`PARTIAL`) |
| RFC-HEXT-001 | HEXT interchange | `HEXTAdapter` (`PARTIAL`) |
| RFC-HEKB-001 | HEKB topology | `HEKBAdapter` put/health/checkpoint only (`PARTIAL`) |

## Implementation-local contracts (non-canonical)

These IDs are used in this repo’s Phase docs. They are **not** under `RFCv3_draft/rfc/**` and are **not** Matrix-authoritative until promoted via RFC Feedback.

| Local ID | Title | In NVS-MCP |
| --- | --- | --- |
| [RFC-NVS-0199](phase2/RFC_COMPLIANCE.md#rfc-nvs-0199-cbac) | Capability & Authorization (CBAC) | Tokens, scopes, HMAC + Ed25519 |
| [RFC-NVS-0200](L-PORT.md) | L-Port / L-ABI + MCP surface | Registry, discover/inspect/invoke, JSON L-ABI |
| [RFC-NVS-0201](phase2/RUNTIME_ARCHITECTURE.md) | Dynamic Layer Negotiation (DLNP) | Negotiate, graph, plan, bind, observe, events |
| [RFC-NVS-0202](phase2/GOVERNANCE.md) | Runtime Governance | Budget, quota, cancel, `execution_plan` |
| [RFC-NVS-0203](phase2/RFC_COMPLIANCE.md#rfc-nvs-0203-distributed-foundation) | Distributed Runtime | Transport-first; in-memory doubles |
| RFC-NVS-0204 | Observability (draft) | In-process metrics + query store |

## Compliance notes

- **Reference implemented:** Phase 1–3 port runtime surfaces (see [phase2](phase2/RFC_COMPLIANCE.md) / [phase3](phase3/RFC_COMPLIANCE.md)).
- **RFC-MCP-001 semantic extensions:** mostly `NOT IMPLEMENTED` / `PARTIAL` (namespace mismatch).
- **Never in this repo:** HEXT core, HEKB store engine, Kernel geometry / risk / EMA / safety.

## Related design docs

- [TRACEABILITY](TRACEABILITY.md)
- [Capability Graph](phase2/CAPABILITY_GRAPH.md)
- [Planner sequence](phase2/PLANNER_SEQUENCE.md)
- [CBAC integration](phase2/CBAC_INTEGRATION.md)
- [Event flow](phase2/EVENT_FLOW.md)
- [Phase 4 TODO](phase3/TODO_PHASE4.md)
