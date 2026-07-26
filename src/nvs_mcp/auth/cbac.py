"""CBAC authorization engine (RFC-NVS-0199)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from nvs_mcp.auth.signer import Signer
from nvs_mcp.auth.tokens import (
    MAX_HOPS,
    CapabilityTokenPayload,
    decode_token,
    hop_signing_material,
    token_hash_for_audit,
)


class AuthorizationError(PermissionError):
    def __init__(self, code: str, message: str, *, unmet: list[str] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.unmet = unmet or []

    def to_dict(self) -> dict[str, Any]:
        return {
            "error_code": self.code,
            "detail": self.message,
            "unmet_requirements": self.unmet,
        }


LAYER_SCOPE = {
    "L0": "scope:L0_read",
    "L1": "scope:L1_read",
    "L2": "scope:L2_execute",
    "L3": "scope:L3_write",
    "L4": "scope:L4_execute",
    "L5": "scope:L5_execute",
    "L6": "scope:L6_control",
    "L7": "scope:L7_execute",
}


class CBACEngine:
    """Capability-Based Access Control — verify tokens, scopes, tenants, budgets."""

    def __init__(
        self,
        *,
        signer: Signer,
        clock: Callable[[], int],
        revocation_store: set[str] | None = None,
    ) -> None:
        self._signer = signer
        self._clock = clock
        self._revoked = revocation_store if revocation_store is not None else set()

    def revoke(self, root_token_hash: str) -> None:
        self._revoked.add(root_token_hash)

    def verify_token(self, raw_token: str) -> CapabilityTokenPayload:
        payload = decode_token(raw_token)
        chain = payload.delegation_chain
        if not chain:
            raise AuthorizationError("ERR_CAPABILITY_TOKEN_MALFORMED", "empty delegation_chain")
        if len(chain) > MAX_HOPS:
            raise AuthorizationError("ERR_CAPABILITY_TOKEN_MALFORMED", "MAX_HOPS exceeded")
        if payload.root_token_hash in self._revoked:
            raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "token revoked")

        now = self._clock() // 1_000_000_000 if self._clock() > 10**12 else self._clock()
        # clock may return ns or seconds; normalize to seconds for TTL compare
        now_s = now if now < 10**11 else now // 1_000_000_000

        prev = chain[0]
        if prev.hop != 0:
            raise AuthorizationError("ERR_CAPABILITY_TOKEN_MALFORMED", "hop0 missing")
        if not self._signer.verify(hop_signing_material(prev), prev.signature):
            raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "hop0 signature invalid")
        if prev.ttl_expires_at < now_s:
            raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "token expired")

        for hop in chain[1:]:
            if hop.hop != prev.hop + 1:
                raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "hop sequence broken")
            if not set(hop.scopes).issubset(set(prev.scopes)):
                raise AuthorizationError(
                    "ERR_AUTHORIZATION_FAILED", "scope not monotonically reduced"
                )
            if hop.ttl_expires_at > prev.ttl_expires_at:
                raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "TTL not monotonically reduced")
            if prev.target_delegate and hop.issuer != prev.target_delegate:
                raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "delegate mismatch")
            if not self._signer.verify(hop_signing_material(hop), hop.signature):
                raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "hop signature invalid")
            if hop.ttl_expires_at < now_s:
                raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "delegated hop expired")
            prev = hop
        return payload

    def effective_scopes(self, payload: CapabilityTokenPayload) -> set[str]:
        return set(payload.delegation_chain[-1].scopes)

    def require_scopes(self, raw_token: str, required: set[str]) -> CapabilityTokenPayload:
        payload = self.verify_token(raw_token)
        have = self.effective_scopes(payload)
        missing = sorted(required - have)
        if missing:
            raise AuthorizationError(
                "INSUFFICIENT_CAPABILITY_SCOPE",
                "missing required scopes",
                unmet=missing,
            )
        return payload

    def require_layer_access(self, raw_token: str, layers: list[str]) -> CapabilityTokenPayload:
        needed = {LAYER_SCOPE[layer] for layer in layers if layer in LAYER_SCOPE}
        needed.add("scope:pipeline_manage")
        return self.require_scopes(raw_token, needed)

    def check_budget_cap(self, payload: CapabilityTokenPayload, requested_cost: int) -> None:
        limit = payload.resource_limits.max_cost_units
        if requested_cost > limit:
            raise AuthorizationError(
                "ERR_CAPABILITY_LIMIT_EXCEEDED",
                f"C_req={requested_cost} > C_limit={limit}",
            )

    def authorize_cancel(
        self,
        raw_token: str,
        *,
        owner_root_hash: str,
        owner_tenant_id: str,
    ) -> CapabilityTokenPayload:
        payload = self.verify_token(raw_token)
        scopes = self.effective_scopes(payload)
        root_hash = payload.root_token_hash
        if root_hash == owner_root_hash:
            return payload
        if payload.tenant_id == owner_tenant_id and "scope:pipeline_manage" in scopes:
            return payload
        if "scope:admin_override" in scopes:
            return payload
        raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "cancel not permitted")

    @staticmethod
    def audit_hash(raw_token: str) -> str:
        return token_hash_for_audit(raw_token)
