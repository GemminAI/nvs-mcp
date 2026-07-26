# TODO — Phase 3 (superseded)

> **Phase 3 is implemented** in [`docs/phase3/`](../phase3/RUNTIME_ARCHITECTURE.md).
> Remaining mesh / isolation work lives in [`docs/phase3/TODO_PHASE4.md`](../phase3/TODO_PHASE4.md).

Historical checklist (kept for archaeology):

- [x] WebSocket event transport (RFC-0201 SHOULD) — `WebSocketBridge`
- [ ] C-ABI / FFI callback notifications → Phase 4+
- [ ] FlatBuffers / gRPC L-ABI transports → Phase 4
- [x] Production Ed25519 signer (HMAC kept for tests) — `Ed25519Signer`
- [ ] Push revocation broadcast across SDRP mesh → Phase 4
- [ ] Full QUIC/gRPC distributed mesh → Phase 4
- [ ] Level-2 SGX attestation → Phase 4
- [ ] Process/cgroup/WASM worker isolation hooks → Phase 4
- [x] Checkpoint HEXT via HEKBAdapter — `CheckpointManager`
- [ ] Live Observation Runtime / Kernel / hekbd compose profile `full` → Phase 4
- [x] Global planner + remote invoke (transport doubles) — Phase 3.2–3.4
- [ ] Rate-limit interceptor on every L-ABI invoke → Phase 4
