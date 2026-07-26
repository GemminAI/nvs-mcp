# NVS-MCP / SensOS Reference Runtime v1.1

RFC-NVS-0199〜0203 に基づく **SensOS AI Runtime** のリファレンス実装です。

単なる MCP Server ではなく、**L-Port/L-ABI + DLNP + CBAC + Governance** を備えた Runtime Layer です。

| コンポーネント | 責務 | 本リポジトリ |
|---|---|---|
| HEXT | Object Standard | Adapter 委譲 |
| HEKB | Immutable Content Store | Adapter 委譲 |
| NVS-Kernel | Geometry / Meaning Physics | Adapter 委譲 |
| **NVS-MCP Runtime** | Discovery / Negotiation / Planning / Binding / Governance / CBAC / MCP | **本実装** |

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest --cov=nvs_mcp
docker compose up --build
python -m nvs_mcp
```

## MCP Tools

### Phase 1 (RFC-0200)
`discover_ports` · `inspect_port` · `invoke_port` · `health_check`

### Phase 2 (RFC-0201/0202)
`negotiate_ports` · `get_capability_graph` · `plan_pipeline` · `bind_pipeline` · `unbind_pipeline` · `observe_pipeline` · `cancel_pipeline`

## Runtime Flow (DLNP)

```
Discovery → Inspection → Negotiation (CBAC)
  → plan_pipeline (Capability Graph search)
  → bind_pipeline → Execution → observe_pipeline / Events (SSE)
```

## Documentation

- Phase 1: `docs/ARCHITECTURE.md`, `docs/L-PORT.md`, `docs/L-ABI.md`
- Phase 2: `docs/phase2/`（Architecture / Graph / Planner / Events / CBAC / Governance / Compliance）

## Non-Goals

Geometry / Curvature / Risk / EMA / Safety → **NVS-Kernel 委譲**  
HEXT / HEKB コアロジック → **再実装しない**
