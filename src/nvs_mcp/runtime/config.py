"""Runtime configuration — YAML/JSON + environment variables (no globals)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class RuntimeConfig(BaseModel):
    """Production bootstrap settings for build_runtime()."""

    plugin_dirs: list[str] = Field(default_factory=list)
    transport: str = "inmemory"
    signer: str = "hmac"  # hmac | ed25519
    signer_secret: str | None = None
    ed25519_seed_hex: str | None = None
    ed25519_key_id: str = "ed25519_root_v1"
    hekb_url: str | None = None
    enable_websocket: bool = True
    register_defaults: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> RuntimeConfig:
        runtime = data.get("runtime") if isinstance(data.get("runtime"), dict) else data
        return cls.model_validate(runtime or {})

    @classmethod
    def from_file(cls, path: str | Path) -> RuntimeConfig:
        p = Path(path)
        text = p.read_text(encoding="utf-8")
        if p.suffix.lower() == ".json":
            data = json.loads(text)
        else:
            try:
                import yaml  # type: ignore

                data = yaml.safe_load(text) or {}
            except ImportError:
                data = _parse_minimal_yaml(text)
        if not isinstance(data, dict):
            raise TypeError("config root must be a mapping")
        return cls.from_mapping(data)

    @classmethod
    def from_env(cls, base: RuntimeConfig | None = None) -> RuntimeConfig:
        cfg = base.model_copy(deep=True) if base is not None else cls()
        if os.getenv("NVS_MCP_TRANSPORT"):
            cfg.transport = os.environ["NVS_MCP_TRANSPORT"]
        if os.getenv("NVS_MCP_SIGNER"):
            cfg.signer = os.environ["NVS_MCP_SIGNER"]
        if os.getenv("NVS_MCP_SIGNER_SECRET"):
            cfg.signer_secret = os.environ["NVS_MCP_SIGNER_SECRET"]
        if os.getenv("NVS_MCP_ED25519_SEED_HEX"):
            cfg.ed25519_seed_hex = os.environ["NVS_MCP_ED25519_SEED_HEX"]
        if os.getenv("NVS_MCP_ED25519_KEY_ID"):
            cfg.ed25519_key_id = os.environ["NVS_MCP_ED25519_KEY_ID"]
        if os.getenv("HEKB_URL"):
            cfg.hekb_url = os.environ["HEKB_URL"]
        if os.getenv("NVS_MCP_PLUGIN_DIRS"):
            cfg.plugin_dirs = [
                p for p in os.environ["NVS_MCP_PLUGIN_DIRS"].split(os.pathsep) if p
            ]
        ws = os.getenv("NVS_MCP_ENABLE_WEBSOCKET")
        if ws is not None:
            cfg.enable_websocket = ws.lower() in {"1", "true", "yes"}
        return cfg


def load_runtime_config(
    config: RuntimeConfig | dict[str, Any] | str | Path | None = None,
    *,
    apply_env: bool = True,
) -> RuntimeConfig:
    if config is None:
        cfg = RuntimeConfig()
    elif isinstance(config, RuntimeConfig):
        cfg = config
    elif isinstance(config, dict):
        cfg = RuntimeConfig.from_mapping(config)
    else:
        cfg = RuntimeConfig.from_file(config)
    return RuntimeConfig.from_env(cfg) if apply_env else cfg


def _parse_minimal_yaml(text: str) -> dict[str, Any]:
    """Tiny YAML subset for config.yaml without PyYAML.

    Supports:
      runtime:
        transport: inmemory
        plugin_dirs:
          - plugins
        enable_websocket: true
    """
    root: dict[str, Any] = {}
    stack: list[tuple[int, dict[str, Any]]] = [(-1, root)]
    list_ctx: tuple[dict[str, Any], str, int] | None = None

    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()

        if line.startswith("- "):
            if list_ctx is None:
                continue
            parent, key, list_indent = list_ctx
            if indent < list_indent:
                list_ctx = None
                continue
            if not isinstance(parent.get(key), list):
                parent[key] = []
                # Drop map placeholder from stack if present
                if len(stack) > 1 and stack[-1][1] is not parent:
                    stack.pop()
            parent[key].append(_scalar(line[2:].strip()))
            continue

        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value == "":
            nested: dict[str, Any] = {}
            parent[key] = nested
            stack.append((indent, nested))
            list_ctx = (parent, key, indent + 1)
            continue
        parent[key] = _scalar(value)
        list_ctx = None

    return root


def _scalar(value: str) -> Any:
    low = value.lower()
    if low in {"true", "yes"}:
        return True
    if low in {"false", "no"}:
        return False
    if low in {"null", "none", "~"}:
        return None
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    try:
        return int(value)
    except ValueError:
        return value
