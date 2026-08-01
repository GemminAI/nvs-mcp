# NVS-MCP Documentation

**NVS-MCP** is a reference runtime for layer-oriented AI systems.
It provides L-Port/L-ABI orchestration, dynamic negotiation, governance, and CBAC.

```
Application
    │
    ▼
NVS-MCP          ← this project (usable alone for discovery / plan / bind / invoke)
    │
    ├── HEXT Adapter      (object standard)
    ├── HEKB Adapter      (immutable store)
    └── Kernel Adapter    (geometry / safety — optional / deferred)
            │
    Community adapters · Commercial SensOS stack
```

You do **not** need a live NVS-Kernel to explore the runtime.
Examples run offline with mock providers.

## Start here

| Page | Purpose |
| --- | --- |
| [Tutorial](tutorial.md) | 5-minute path from install to a bound pipeline |
| [Examples](guide/examples.md) | Script catalog under `examples/` |
| [Architecture](guide/architecture.md) | Boundaries, layers, adapters |
| [RFC Index](rfc.md) | Canonical RFCs + local 0199 … 0204 contracts |
| [Traceability](TRACEABILITY.md) | RFC ↔ module ↔ API ↔ experiment ↔ validation |
| [Alignment](ALIGNMENT.md) | Architecture alignment summary |
| [Semantic Extension](SEMANTIC_EXTENSION.md) | RFC-MCP-001 tools/resources deliverable |
| [FAQ](faq.md) | Common questions |

## Repository entry points

- [GitHub](https://github.com/GemminAI/nvs-mcp)
- [Release v0.2.0](https://github.com/GemminAI/nvs-mcp/releases/tag/v0.2.0)
- [README](https://github.com/GemminAI/nvs-mcp#readme)
