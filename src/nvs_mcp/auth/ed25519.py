"""Production Capability Signer — Ed25519 with key id + rotation (RFC-0199)."""

from __future__ import annotations

import base64
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
)


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _b64d(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


class Ed25519Signer:
    """Ed25519 signer with key-id tracking and rotation support.

    Deterministic when seeded with an explicit private key seed (32 bytes).
    """

    def __init__(
        self,
        *,
        private_key: Ed25519PrivateKey | None = None,
        seed: bytes | None = None,
        key_id: str = "ed25519_root_v1",
    ) -> None:
        if private_key is not None:
            self._private = private_key
        elif seed is not None:
            if len(seed) != 32:
                raise ValueError("Ed25519 seed must be 32 bytes")
            self._private = Ed25519PrivateKey.from_private_bytes(seed)
        else:
            self._private = Ed25519PrivateKey.generate()
        self._public = self._private.public_key()
        self._key_id = key_id
        self._history: list[dict[str, Any]] = [
            {"key_id": key_id, "public_key": self.public_key_b64, "status": "active"}
        ]
        self._retired: dict[str, Ed25519PublicKey] = {}

    @property
    def key_id(self) -> str:
        return self._key_id

    @property
    def public_key_b64(self) -> str:
        return _b64(
            self._public.public_bytes(Encoding.Raw, PublicFormat.Raw)
        )

    def export_private_seed(self) -> bytes:
        return self._private.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption())

    def sign(self, material: bytes) -> str:
        return _b64(self._private.sign(material))

    def verify(self, material: bytes, signature: str) -> bool:
        try:
            sig = _b64d(signature)
        except (ValueError, TypeError):
            return False
        try:
            self._public.verify(sig, material)
            return True
        except InvalidSignature:
            pass
        for pub in self._retired.values():
            try:
                pub.verify(sig, material)
                return True
            except InvalidSignature:
                continue
        return False

    def rotation(self, *, new_key_id: str, seed: bytes | None = None) -> dict[str, Any]:
        """Retire the active key and activate a new Ed25519 keypair."""
        self._retired[self._key_id] = self._public
        for entry in self._history:
            if entry["key_id"] == self._key_id:
                entry["status"] = "retired"
        if seed is not None:
            if len(seed) != 32:
                raise ValueError("Ed25519 seed must be 32 bytes")
            self._private = Ed25519PrivateKey.from_private_bytes(seed)
        else:
            self._private = Ed25519PrivateKey.generate()
        self._public = self._private.public_key()
        self._key_id = new_key_id
        entry = {
            "key_id": new_key_id,
            "public_key": self.public_key_b64,
            "status": "active",
        }
        self._history.append(entry)
        return dict(entry)

    def key_history(self) -> list[dict[str, Any]]:
        return [dict(e) for e in self._history]
