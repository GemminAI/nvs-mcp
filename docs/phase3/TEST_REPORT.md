# Phase 3 Coverage Report

Run:

```bash
pytest --cov=nvs_mcp --cov-report=term-missing
```

Measured (2026-07-26):

| Metric | Value |
| --- | --- |
| Tests | **59 passed** |
| Coverage | **86.63%** (≥ 85% required) |
| Clock | Fixed (`FIXED_NOW`) |
| Transports | `InMemoryTransport` only |
| Doubles | `FakeRemoteRuntime`, `MockCheckpointStore` |

Success criteria:

- Existing Phase 1 + Phase 2 tests pass
- New Phase 3 tests pass (remote, session/checkpoint, crypto/events/metrics, bootstrap)
- Coverage ≥ 85%
- Offline / fixed clock / InMemoryTransport / FakeRemoteRuntime / MockCheckpointStore only

Coverage omit (external / entrypoints): cloud provider network stubs, `http/`, `__main__.py`.
