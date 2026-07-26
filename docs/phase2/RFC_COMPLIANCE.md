# RFC Compliance Checklist (0199–0203)

## RFC-NVS-0199 CBAC

| Requirement | Status |
|---|---|
| Capability token (`cap_tok_v1.` + base64url JSON) | ✅ |
| Secret vs hash separation | ✅ |
| Delegation chain verification (hops, scope↓, TTL↓) | ✅ |
| Scope taxonomy mapping to actions | ✅ |
| Tenant isolation on cancel | ✅ |
| `C_req <= C_limit` | ✅ |
| Revocation via root_token_hash | ✅ |
| Ed25519/KMS production crypto | ⏳ Phase 3 (HMAC reference signer) |

## RFC-NVS-0200 L-Port / L-ABI

| Requirement | Status |
|---|---|
| Port as HEXT object | ✅ (Phase 1) |
| discover / inspect / invoke | ✅ |
| JSON L-ABI transport | ✅ |
| Provider DI | ✅ |

## RFC-NVS-0201 DLNP

| Requirement | Status |
|---|---|
| negotiate_ports | ✅ |
| plan_pipeline | ✅ |
| bind / unbind | ✅ |
| observe_pipeline | ✅ |
| Capability Graph | ✅ |
| Plugin hot load | ✅ |
| SSE event bus | ✅ |
| WebSocket transport | ⏳ Phase 3 |
| C-ABI callbacks | ⏳ Phase 3 |

## RFC-NVS-0202 Governance

| Requirement | Status |
|---|---|
| type: execution_plan | ✅ |
| type: partial_execution_outcome | ✅ |
| Budget / cost units | ✅ |
| cancel_pipeline | ✅ |
| Quota engine | ✅ |
| Process/cgroup isolation | ⏳ Phase 3 |

## RFC-NVS-0203 Distributed Foundation

| Requirement | Status |
|---|---|
| RemotePort | ✅ |
| VirtualPortProxy | ✅ |
| RemoteRegistry + replay protection | ✅ |
| Transport interface (no net in core) | ✅ |
| Full QUIC/gRPC mesh | ⏳ Phase 3 |
| SGX attestation | ⏳ Phase 3 |
