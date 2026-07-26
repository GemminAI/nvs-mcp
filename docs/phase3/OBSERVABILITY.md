# Observability Diagram (RFC-NVS-0204 draft)

```mermaid
graph LR
  Runtime --> Obs[ObservabilityStore]
  Runtime --> Metrics[RuntimeMetrics]
  Obs --> T[Execution Timeline]
  Obs --> N[Negotiation History]
  Obs --> P[Pipeline History]
  Obs --> Top[Topology History]
  Obs --> S[Runtime Statistics]
  Metrics --> S
```

Queryable via `query_observability`:

| `kind` | Returns |
| --- | --- |
| `timeline` | Execution timeline (filter session/pipeline) |
| `negotiations` | Negotiation history |
| `pipelines` | Pipeline history |
| `topology` | Topology change history |
| `statistics` | Counts + metrics snapshot |

This is a **draft** surface for RFC-0204 — in-memory, deterministic, offline.
