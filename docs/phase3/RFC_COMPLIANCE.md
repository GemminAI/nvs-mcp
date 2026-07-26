# Updated RFC Compliance — Phase 3

| RFC | Topic | Status |
| --- | --- | --- |
| 0199 | CBAC | ✅ HMAC + ✅ Ed25519Signer (DI); KMS hardware still external |
| 0200 | L-Port / L-ABI | ✅ unchanged, backward compatible |
| 0201 | DLNP + events | ✅ SSE + ✅ WebSocketBridge adapter |
| 0202 | Governance | ✅ cancel / quota / plans; isolation still Phase 4 |
| 0203 | Distributed | ✅ RemoteRegistry API, discovery, global planner, invoke_remote, sessions, checkpoints, transport-first |
| 0204 | Observability (draft) | ✅ queryable histories + metrics |

## Explicitly deferred

- Production QUIC / gRPC mesh transports
- Process / cgroup / WASM isolation
- Hardware attestation (SGX)
- Kernel / HEKB / HEXT internals
