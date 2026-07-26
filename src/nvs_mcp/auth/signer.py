"""Signer protocol — HMAC (tests) and Ed25519 (production) share this shape."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Signer(Protocol):
    """Minimal signing surface used by CBAC / token issuance."""

    def sign(self, material: bytes) -> str: ...

    def verify(self, material: bytes, signature: str) -> bool: ...
