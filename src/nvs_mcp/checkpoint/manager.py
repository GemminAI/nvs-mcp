"""CheckpointManager — save / restore / list HEXT checkpoints via HEKBAdapter."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol
from uuid import uuid4


class CheckpointStore(Protocol):
    def put_object(self, layer_object: dict[str, Any]) -> str: ...

    def get_object(self, object_id: str) -> dict[str, Any] | None: ...


class MockCheckpointStore:
    """In-memory store for deterministic tests (does not implement HEKB)."""

    def __init__(self) -> None:
        self._objects: dict[str, dict[str, Any]] = {}

    def put_object(self, layer_object: dict[str, Any]) -> str:
        cid = layer_object.get("id") or f"ckpt_{uuid4().hex[:12]}"
        self._objects[str(cid)] = dict(layer_object)
        return str(cid)

    def get_object(self, object_id: str) -> dict[str, Any] | None:
        obj = self._objects.get(object_id)
        return None if obj is None else dict(obj)


class CheckpointManager:
    """Persists checkpoint HEXT objects through HEKBAdapter (or test double)."""

    def __init__(
        self,
        *,
        store: CheckpointStore,
        clock: Callable[[], int],
    ) -> None:
        self._store = store
        self._clock = clock
        self._index: dict[str, dict[str, Any]] = {}  # checkpoint_id -> meta

    def save_checkpoint(
        self,
        *,
        session_id: str,
        pipeline_id: str | None = None,
        step: int = 0,
        state: dict[str, Any] | None = None,
        labels: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        now = self._clock()
        checkpoint_id = f"ckpt_{uuid4().hex[:12]}"
        hext = {
            "type": "checkpoint",
            "id": checkpoint_id,
            "created_ns": now,
            "session_id": session_id,
            "pipeline_id": pipeline_id,
            "step": step,
            "state": dict(state or {}),
            "labels": {
                "nvs_mcp": "phase3",
                **{k: str(v) for k, v in (labels or {}).items()},
            },
        }
        content_id = self._store.put_object(hext)
        meta = {
            "checkpoint_id": checkpoint_id,
            "content_id": content_id,
            "session_id": session_id,
            "pipeline_id": pipeline_id,
            "step": step,
            "created_ns": now,
        }
        self._index[checkpoint_id] = meta
        return {**meta, "hext": hext}

    def restore_checkpoint(self, checkpoint_id: str) -> dict[str, Any]:
        meta = self._index.get(checkpoint_id)
        if meta is None:
            # Try direct content id lookup
            obj = self._store.get_object(checkpoint_id)
            if obj is None:
                raise KeyError(f"unknown checkpoint: {checkpoint_id}")
            return {"checkpoint_id": checkpoint_id, "hext": obj, "content_id": checkpoint_id}
        obj = self._store.get_object(meta["content_id"])
        if obj is None:
            raise KeyError(f"checkpoint payload missing: {checkpoint_id}")
        return {**meta, "hext": obj}

    def list_checkpoints(self, *, session_id: str | None = None) -> list[dict[str, Any]]:
        items = list(self._index.values())
        if session_id is not None:
            items = [m for m in items if m.get("session_id") == session_id]
        return sorted(items, key=lambda m: m.get("created_ns", 0))
