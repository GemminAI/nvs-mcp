# Phase 2 Test Report

## Summary

| Metric | Value |
|---|---|
| Tests | **40 passed** |
| Line coverage | **82%** (`nvs_mcp`) |
| External APIs | None (Mock providers only) |
| Determinism | Fixed clock + MockProvider |

## Suites

| Suite | File | Focus |
|---|---|---|
| Negotiation | `test_negotiation.py` | NEGOTIATED / INCOMPATIBLE |
| Capability Graph | `test_capability_graph.py` | DAG edges |
| Planner | `test_planner.py` | Graph search + CBAC denial |
| Binding | `test_binding.py` | bind / observe / unbind |
| Governance | `test_governance.py` | cancel + audit hash |
| CBAC | `test_cbac.py` | scopes, budget, revoke |
| Event Bus | `test_event_bus.py` | publish / SSE / bind events |
| Plugin Loading | `test_plugin_loader.py` | hot load/unload |
| Distributed | `test_distributed.py` | proxy + replay protection |
| Phase 1 regression | invoke/registry/mcp/... | preserved |

## Coverage Report

Generate locally:

```bash
pytest --cov=nvs_mcp --cov-report=term-missing --cov-report=json:coverage.json
```

Artifact: `coverage.json` (gitignored).
