# FAQ

## Do I need NVS-Kernel to use NVS-MCP?

**No.** Kernel is optional. Offline, `KernelAdapter` returns a deferred geometry
result. Discovery, planning, binding, CBAC, and mock invoke work without Kernel.

## Do I need a live HEKB daemon?

**No for examples/tests.** `HEKBAdapter` falls back to an offline content-hash
blob store when `hekb` SDK / `hekbd` is unavailable. Production deployments
should point `HEKB_URL` at a real HEKB service.

## Is this just another MCP server?

MCP is the **exposure surface**. The product is a **layer runtime**
(L-Port / L-ABI / DLNP / CBAC / governance). Traditional MCP exposes tools;
NVS-MCP exposes runtime layers.

## Where does SensOS fit?

SensOS is a larger stack that **uses** this runtime architecture.
NVS-MCP is the open reference runtime; SensOS may add commercial or product
integrations around the same contracts.

## Is multi-node distributed execution ready?

**Transport-first yes; production mesh no.** Phase 3 provides RemoteRegistry,
`discover_remote_ports`, global planner placement, `invoke_remote`, sessions,
and checkpoints over `DistributedTransport` (`InMemoryTransport` for tests).
QUIC/gRPC mesh transports are Phase 4.

## Why HMAC for CBAC instead of Ed25519?

HMAC remains the **default for deterministic tests**. Production bootstrap can
select `Ed25519Signer` via `config.signer=ed25519` or DI. Key rotation and
`key_id` are supported; hardware KMS remains an external concern.

## Can I swap OpenAI for a local model?

Yes, at the **provider / L-Port** boundary. Same input/output contract
(`L1_ObservationObject` → `L2_SemanticFeature`), different
`provider.implementation` resolved via DI.

## Where are the RFCs?

See the [RFC index](rfc.md) and `docs/phase2/RFC_COMPLIANCE.md` in the repository.
Canonical RFC text lives with the NVS Architecture working group documents.
