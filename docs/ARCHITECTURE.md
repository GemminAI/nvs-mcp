# Architecture — NVS-MCP Runtime

```
+-----------------------------------------------------------------------------------+
|                        SensOS (AI Runtime Operating System)                       |
+-----------------------------------------------------------------------------------+
|  NVS-MCP Runtime Layer                                                            |
|   - Layer Discovery (discover_ports)                                              |
|   - Port Registry / Lifecycle                                                     |
|   - L-ABI Dispatch (JSON transport v1)                                            |
|   - MCP Server                                                                    |
+-----------------------------------------------------------------------------------+
      |                |                 |                  |
      v                v                 v                  v
  HEXTAdapter     HEKBAdapter      KernelAdapter     ObservationAdapter
  (standard)      (store)          (geometry)        (L1 observe)
      |                |                 |                  |
      v                v                 v                  v
   hext/           hekb-core         nvs-kernel        observation-runtime
   semantic-annotator
```

## Clean Architecture Layers

1. **MCP Interface** (`nvs_mcp.mcp`) — Tool 公開
2. **Runtime Application** (`nvs_mcp.runtime`) — Orchestration
3. **Domain** (`ports`, `registry`, `abi`) — L-Port / L-ABI
4. **Providers** (`providers`) — DI 経由の L2 実装
5. **Adapters** (`adapters`) — 既存資産への境界

## Responsibility Boundary

- Runtime **owns**: discovery, registry, lifecycle, ABI dispatch, MCP exposure
- Runtime **delegates**: HEXT generation, HEKB persistence, Kernel geometry

For the public docs positioning (Kernel optional, community/commercial adapters), see [Architecture guide](guide/architecture.md).
