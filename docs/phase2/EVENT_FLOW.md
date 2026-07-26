# Event Flow Diagram

```mermaid
flowchart TB
  subgraph producers
    P[PluginLoader]
    B[PipelineBinder]
    G[Governance cancel]
    R[Registry status changes]
  end

  P -->|PORT_REGISTERED / TOPOLOGY_CHANGED| BUS[EventBus]
  B -->|PIPELINE_CREATED / BOUND / UNBOUND| BUS
  G -->|PIPELINE_FAILED| BUS
  R -->|PORT_OFFLINE / PORT_DEGRADED| BUS

  BUS --> HIST[In-memory history]
  BUS --> SSE[SSEBridge MUST]
  SSE -.->|future| WS[WebSocket SHOULD]
```

Events: `PORT_REGISTERED`, `PORT_OFFLINE`, `PORT_DEGRADED`, `PIPELINE_CREATED`, `PIPELINE_BOUND`, `PIPELINE_UNBOUND`, `PIPELINE_FAILED`, `TOPOLOGY_CHANGED`, `TOKEN_REVOKED`
