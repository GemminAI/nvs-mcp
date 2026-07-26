# RFC Index

NVS-MCP implements the **runtime** side of the NVS RFC series.
RFCs are the contract; this repository is a reference implementation.

| RFC | Title | In NVS-MCP |
| --- | --- | --- |
| [RFC-NVS-0199](phase2/RFC_COMPLIANCE.md#rfc-nvs-0199-cbac) | Capability & Authorization (CBAC) | Tokens, scopes, tenant checks, hash-only audit |
| [RFC-NVS-0200](L-PORT.md) | L-Port / L-ABI + MCP surface | Registry, discover/inspect/invoke, JSON L-ABI |
| [RFC-NVS-0201](phase2/RUNTIME_ARCHITECTURE.md) | Dynamic Layer Negotiation (DLNP) | Negotiate, graph, plan, bind, observe, events |
| [RFC-NVS-0202](phase2/GOVERNANCE.md) | Runtime Governance | Budget, quota, cancel, `execution_plan` |
| [RFC-NVS-0203](phase2/RFC_COMPLIANCE.md#rfc-nvs-0203-distributed-foundation) | Distributed Runtime | Interfaces / in-process doubles only |

## Compliance notes

- **Implemented:** Phase 1 + Phase 2 runtime surfaces (see [compliance checklist](phase2/RFC_COMPLIANCE.md)).
- **Not claimed complete:** multi-node mesh, production Ed25519/KMS, WebSocket events.
- **Never in this repo:** HEXT core, HEKB store engine, Kernel geometry / risk / EMA / safety.

## Related design docs

- [Capability Graph](phase2/CAPABILITY_GRAPH.md)
- [Planner sequence](phase2/PLANNER_SEQUENCE.md)
- [CBAC integration](phase2/CBAC_INTEGRATION.md)
- [Event flow](phase2/EVENT_FLOW.md)
- [Phase 3 TODO](phase2/TODO_PHASE3.md)
