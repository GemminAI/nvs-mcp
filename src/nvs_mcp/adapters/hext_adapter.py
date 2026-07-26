"""HEXTAdapter — delegates HEXT object construction/validation to existing assets.

Does NOT reimplement the HEXT Standard. Prefers:
  - semantic_annotator.annotate / validation.validate_observation
  - hext schema URIs for port objects
Falls back to a thin projection wrapper when SDKs are unavailable.
"""

from __future__ import annotations

import time
from typing import Any


class HEXTAdapter:
    """Adapter boundary to HEXT Standard / Semantic Annotator."""

    def __init__(self) -> None:
        self._annotate = None
        self._validate_observation = None
        try:
            from semantic_annotator import annotate  # type: ignore

            self._annotate = annotate
        except ImportError:
            pass
        try:
            from validation.validator import validate_observation  # type: ignore

            self._validate_observation = validate_observation
        except ImportError:
            pass

    @property
    def backend(self) -> str:
        if self._annotate is not None:
            return "semantic_annotator"
        return "projection"

    def to_observation(self, raw: Any, *, source: str = "nvs-mcp") -> dict[str, Any]:
        if self._annotate is not None:
            return self._annotate(raw, source_type="text", source_ref=source, validate=True)
        text = raw if isinstance(raw, str) else str(raw.get("raw_data", raw) if isinstance(raw, dict) else raw)
        obj = {
            "type": "L1_ObservationObject",
            "timestamp_ns": time.time_ns(),
            "source": source,
            "confidence": 1.0,
            "raw_data": text,
        }
        if self._validate_observation is not None:
            self._validate_observation(obj)
        return obj

    def canonicalize_port(self, port_dict: dict[str, Any]) -> dict[str, Any]:
        """Ensure port dict is a HEXT port object projection."""
        out = dict(port_dict)
        out.setdefault("type", "port")
        required = ("id", "layer", "version", "input", "output", "capabilities", "provider", "status")
        missing = [k for k in required if k not in out]
        if missing:
            raise ValueError(f"invalid HEXT port object; missing: {missing}")
        return out

    def wrap_layer_output(
        self,
        *,
        layer_type: str,
        payload: dict[str, Any],
        provenance: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Project provider/runtime output into a HEXT-shaped object without inventing store IDs."""
        return {
            "type": layer_type,
            "created_ns": time.time_ns(),
            "attributes": {},
            "labels": {k: str(v) for k, v in (provenance or {}).items()},
            "payload": payload,
        }
