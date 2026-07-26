"""Capability token encode/decode (RFC-NVS-0199).

Deterministic HMAC-SHA256 signatures for reference runtime / tests.
Production may swap Signer via DI without changing CBACEngine.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from nvs_mcp.auth.signer import Signer


TOKEN_PREFIX = "cap_tok_v1."
MAX_HOPS = 5
MAX_HOP_TTL_SECONDS = 10


class ResourceLimits(BaseModel):
    max_cost_units: int = 500
    max_concurrency: int = 10


class DelegationHop(BaseModel):
    hop: int
    issuer: str
    signer_pubkey_id: str
    scopes: list[str]
    ttl_expires_at: int
    nonce: str
    signature: str = ""
    target_delegate: str | None = None


class CapabilityTokenPayload(BaseModel):
    root_token_hash: str
    tenant_id: str
    agent_id: str
    resource_limits: ResourceLimits = Field(default_factory=ResourceLimits)
    delegation_chain: list[DelegationHop]


class TokenSigner:
    """Interface-first signer (HMAC reference implementation)."""

    def __init__(self, secret: bytes) -> None:
        self._secret = secret

    def sign(self, material: bytes) -> str:
        digest = hmac.new(self._secret, material, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")

    def verify(self, material: bytes, signature: str) -> bool:
        expected = self.sign(material)
        return hmac.compare_digest(expected, signature)


def hop_signing_material(hop: DelegationHop) -> bytes:
    body = {
        "hop": hop.hop,
        "issuer": hop.issuer,
        "signer_pubkey_id": hop.signer_pubkey_id,
        "scopes": sorted(hop.scopes),
        "ttl_expires_at": hop.ttl_expires_at,
        "nonce": hop.nonce,
        "target_delegate": hop.target_delegate,
    }
    return json.dumps(body, separators=(",", ":"), sort_keys=True).encode("utf-8")


def compute_root_token_hash(hop0: DelegationHop) -> str:
    return hashlib.sha256(hop_signing_material(hop0)).hexdigest()


def encode_token(payload: CapabilityTokenPayload) -> str:
    raw = json.dumps(payload.model_dump(mode="json"), separators=(",", ":"), sort_keys=True).encode(
        "utf-8"
    )
    return TOKEN_PREFIX + base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_token(raw_token: str) -> CapabilityTokenPayload:
    if not raw_token.startswith(TOKEN_PREFIX):
        raise ValueError("ERR_CAPABILITY_TOKEN_MALFORMED")
    b64 = raw_token[len(TOKEN_PREFIX) :]
    padding = "=" * (-len(b64) % 4)
    data = base64.urlsafe_b64decode(b64 + padding)
    return CapabilityTokenPayload.model_validate_json(data)


def issue_root_token(
    *,
    signer: TokenSigner | Signer,
    tenant_id: str,
    agent_id: str,
    scopes: list[str],
    ttl_expires_at: int,
    nonce: str,
    issuer: str = "kms_authority_test",
    signer_pubkey_id: str = "kms_root_key_v1",
    resource_limits: ResourceLimits | None = None,
) -> str:
    hop = DelegationHop(
        hop=0,
        issuer=issuer,
        signer_pubkey_id=signer_pubkey_id,
        scopes=list(scopes),
        ttl_expires_at=ttl_expires_at,
        nonce=nonce,
    )
    hop.signature = signer.sign(hop_signing_material(hop))
    payload = CapabilityTokenPayload(
        root_token_hash=compute_root_token_hash(hop),
        tenant_id=tenant_id,
        agent_id=agent_id,
        resource_limits=resource_limits or ResourceLimits(),
        delegation_chain=[hop],
    )
    return encode_token(payload)


def token_hash_for_audit(raw_token: str) -> str:
    """SHA-256 of raw secret — never persist the secret itself."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
