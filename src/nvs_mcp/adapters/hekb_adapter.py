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
            except (OSError, RuntimeError, ValueError, TypeError, AttributeError):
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
            except (OSError, RuntimeError, ValueError, TypeError, AttributeError) as exc:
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
            return (
                None
                if obj is None
                else {"id": obj.id, "kind": str(obj.kind), "labels": dict(obj.labels)}
            )
        if self._mode == "hekb_store" and self._store is not None:
            obj = self._store.get(object_id)
            return (
                None
                if obj is None
                else {"id": obj.id, "kind": str(obj.kind), "labels": dict(obj.labels)}
            )
        return self._offline.get(object_id)

    # --- RFC-MCP-001 HEKB semantic surface (adapter boundary only) ---

    def query(
        self,
        *,
        query: str,
        limit: int = 20,
        filters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Semantic search — prefer HEKB SDK/HTTP; offline indexes opaque blobs only."""
        filters = filters or {}
        delegated = self._delegate_hekb_call(
            "query",
            {"query": query, "limit": limit, "filters": filters},
            http_paths=("/v1/query", "/query", "/v1/search", "/search"),
        )
        if delegated is not None:
            return delegated

        hits: list[dict[str, Any]] = []
        needle = query.strip().lower()
        for object_id, obj in self._offline.items():
            if filters.get("type") and str(obj.get("type")) != str(filters["type"]):
                continue
            blob = json.dumps(obj, sort_keys=True, default=str).lower()
            if needle and needle not in blob:
                continue
            hits.append({"id": object_id, "object": obj, "score": 1.0})
            if len(hits) >= limit:
                break
        return {
            "semantic_tool": "hekb.query",
            "backend": self._mode,
            "query": query,
            "filters": filters,
            "hits": hits,
            "count": len(hits),
            "note": "offline_blob index; not a HEKB topology engine",
        }

    def causal_graph(
        self,
        *,
        root_id: str | None = None,
        depth: int = 2,
    ) -> dict[str, Any]:
        """Traverse causal dynamics — prefer HEKB; offline projects stored edges only."""
        delegated = self._delegate_hekb_call(
            "causal_graph",
            {"root_id": root_id, "depth": depth},
            http_paths=("/v1/causal/graph", "/causal/graph", "/v1/graph"),
        )
        if delegated is not None:
            return delegated

        nodes: list[dict[str, Any]] = []
        edges: list[dict[str, Any]] = []
        for object_id, obj in self._offline.items():
            if root_id and object_id != root_id and obj.get("parent_id") != root_id and depth <= 0:
                continue
            labels = obj.get("labels") if isinstance(obj.get("labels"), dict) else {}
            nodes.append(
                {
                    "id": object_id,
                    "type": obj.get("type"),
                    "labels": labels,
                }
            )
            parent = obj.get("parent_id") or labels.get("parent_id")
            if parent:
                edges.append({"from": str(parent), "to": object_id, "relation": "causal"})
            for child in obj.get("children") or labels.get("children") or []:
                edges.append({"from": object_id, "to": str(child), "relation": "causal"})
        return {
            "semantic_tool": "hekb.causal_graph",
            "backend": self._mode,
            "root_id": root_id,
            "depth": depth,
            "nodes": nodes[: max(1, depth) * 50],
            "edges": edges[: max(1, depth) * 100],
            "note": "offline_blob projection; HEKB causal engine not embedded",
        }

    def context_project(
        self,
        *,
        query: str | None = None,
        object_ids: list[str] | None = None,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Project causal/context subgraphs into reasoning context."""
        delegated = self._delegate_hekb_call(
            "context_project",
            {"query": query, "object_ids": object_ids, "limit": limit},
            http_paths=("/v1/context/project", "/context/project"),
        )
        if delegated is not None:
            return delegated

        projected: list[dict[str, Any]] = []
        if object_ids:
            for oid in object_ids[:limit]:
                obj = self.get_object(oid)
                if obj is not None:
                    projected.append({"id": oid, "object": obj})
        elif query:
            projected = [
                {"id": h["id"], "object": h["object"]}
                for h in self.query(query=query, limit=limit).get("hits") or []
            ]
        else:
            for oid, obj in list(self._offline.items())[-limit:]:
                projected.append({"id": oid, "object": obj})
        return {
            "semantic_tool": "hekb.context_project",
            "backend": self._mode,
            "context": {
                "type": "hekb_reasoning_context",
                "items": projected,
                "count": len(projected),
            },
            "note": "offline_blob projection; not HEKB core semantics",
        }

    def world_state(self) -> dict[str, Any]:
        """Global environmental state snapshot for MCP Resource hekb://world/state."""
        delegated = self._delegate_hekb_call(
            "world_state",
            {},
            http_paths=("/v1/world/state", "/world/state"),
        )
        if delegated is not None:
            return delegated
        objects = [
            {"id": oid, "type": obj.get("type"), "labels": obj.get("labels") or {}}
            for oid, obj in self._offline.items()
        ]
        return {
            "type": "hekb_world_state",
            "backend": self._mode,
            "object_count": len(objects),
            "objects": objects[-100:],
            "note": "offline_blob inventory; not HEKB world model engine",
        }

    def _delegate_hekb_call(
        self,
        method: str,
        payload: dict[str, Any],
        *,
        http_paths: tuple[str, ...],
    ) -> dict[str, Any] | None:
        """Try SDK method, then HTTP paths; return None to use offline shim."""
        target = self._client if self._mode == "hekb_client" else self._store
        if target is not None and hasattr(target, method):
            try:
                result = getattr(target, method)(
                    **{k: v for k, v in payload.items() if v is not None}
                )
                if isinstance(result, dict):
                    result.setdefault("semantic_tool", f"hekb.{method}")
                    result.setdefault("backend", self._mode)
                    return result
                return {"semantic_tool": f"hekb.{method}", "backend": self._mode, "result": result}
            except (TypeError, ValueError, AttributeError, OSError, RuntimeError) as exc:
                return {
                    "semantic_tool": f"hekb.{method}",
                    "backend": self._mode,
                    "status": "DEFERRED",
                    "error": str(exc),
                }

        if self._mode == "hekb_client" and self._client is not None:
            import httpx

            base = getattr(self._client, "base_url", None) or self.base_url
            try:
                with httpx.Client(timeout=10.0) as client:
                    for path in http_paths:
                        resp = client.post(f"{str(base).rstrip('/')}{path}", json=payload)
                        if resp.status_code == 404:
                            continue
                        if resp.status_code < 400:
                            data = resp.json()
                            if isinstance(data, dict):
                                data.setdefault("semantic_tool", f"hekb.{method}")
                                data.setdefault("backend", self._mode)
                                return data
                            return {
                                "semantic_tool": f"hekb.{method}",
                                "backend": self._mode,
                                "result": data,
                            }
            except (httpx.HTTPError, OSError, ValueError, TypeError):
                return None
        return None
