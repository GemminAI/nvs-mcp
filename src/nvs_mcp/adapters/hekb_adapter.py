"""HEKBAdapter — delegates immutable content storage to HEKB Core.

Does NOT reimplement HEKB. Prefers:
  - hekb.HekbClient → hekbd HTTP
  - hekb.KnowledgeStore in-process (official SDK)
Offline fallback stores only opaque blobs for runtime continuity and is clearly marked.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from typing import Any


class HEKBAdapter:
    """Adapter boundary to HEKB Core (content-addressed store)."""

    def __init__(self, *, base_url: str | None = None) -> None:
        self.base_url = base_url or os.getenv("HEKB_URL", "http://127.0.0.1:8100")
        self._client = None
        self._store = None
        self._mode = "offline_blob"
        self._offline: dict[str, dict[str, Any]] = {}

        try:
            from hekb import HextKind, HextObject, KnowledgeStore  # type: ignore
            from hekb.client import HekbClient  # type: ignore
            from hekb.codec import seal  # type: ignore

            self._HextKind = HextKind
            self._HextObject = HextObject
            self._seal = seal
            self._client = HekbClient(base_url=self.base_url)
            try:
                self._client.health()
                self._mode = "hekb_client"
            except Exception:
                self._store = KnowledgeStore()
                self._mode = "hekb_store"
        except ImportError:
            self._HextKind = None
            self._HextObject = None
            self._seal = None

    @property
    def backend(self) -> str:
        return self._mode

    def health(self) -> dict[str, Any]:
        if self._mode == "hekb_client" and self._client is not None:
            try:
                return {"backend": self._mode, "healthy": True, "detail": self._client.health()}
            except Exception as exc:
                return {"backend": self._mode, "healthy": False, "error": str(exc)}
        return {"backend": self._mode, "healthy": True}

    def put_object(self, layer_object: dict[str, Any]) -> str:
        """Persist a layer object via HEKB when available; never invent HEKB semantics."""
        if self._mode in {"hekb_client", "hekb_store"} and self._HextObject is not None:
            obj = self._HextObject(
                kind=self._HextKind.OBSERVATION,
                created_ns=int(layer_object.get("created_ns") or time.time_ns()),
                vector=list(layer_object.get("vector") or []),
                attributes={
                    k: float(v)
                    for k, v in (layer_object.get("attributes") or {}).items()
                    if isinstance(v, (int, float))
                },
                labels={
                    "type": str(layer_object.get("type", "unknown")),
                    "nvs_mcp": "1.0.0",
                    **{
                        k: str(v)
                        for k, v in (layer_object.get("labels") or {}).items()
                        if isinstance(v, (str, int, float, bool))
                    },
                },
            )
            if self._mode == "hekb_client" and self._client is not None:
                return self._client.put(obj)
            assert self._store is not None
            return self._store.put(obj)

        # Offline continuity shim — NOT HEKB; content hash of canonical JSON only.
        canonical = json.dumps(layer_object, sort_keys=True, separators=(",", ":")).encode("utf-8")
        object_id = hashlib.sha256(canonical).hexdigest()
        self._offline[object_id] = layer_object
        return object_id

    def get_object(self, object_id: str) -> dict[str, Any] | None:
        if self._mode == "hekb_client" and self._client is not None:
            obj = self._client.get(object_id)
            return None if obj is None else {"id": obj.id, "kind": str(obj.kind), "labels": dict(obj.labels)}
        if self._mode == "hekb_store" and self._store is not None:
            obj = self._store.get(object_id)
            return None if obj is None else {"id": obj.id, "kind": str(obj.kind), "labels": dict(obj.labels)}
        return self._offline.get(object_id)
