# Capability Graph Diagram

```mermaid
flowchart LR
  L0[L0_Ingest] -->|L0_RawPayload / L-ABI| L1[L1_Observation]
  L1 -->|L1_ObservationObject| L2M[L2_Mock]
  L1 --> L2L[L2_Local]
  L1 --> L2O[L2_OpenAI]
  L2M -->|L2_SemanticFeature| L3[L3_HEKB]
  L2L --> L3
  L2O --> L3
  L3 -->|L3_HEXTObject| L4[L4_Kernel]

  classDef node fill:#0f172a,stroke:#38bdf8,color:#e2e8f0;
```

- **Node** = L-Port (HEXT `type: port`)
- **Edge** = negotiated compatible L-ABI (schema + ABI + transport)
- Built dynamically via `get_capability_graph()` — never hardcoded routes
