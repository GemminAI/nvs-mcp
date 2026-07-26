"""Phase 3.11 — production bootstrap via config + env."""

from __future__ import annotations

from pathlib import Path

from nvs_mcp.auth import Ed25519Signer
from nvs_mcp.providers.factory import build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.bootstrap import build_runtime
from nvs_mcp.runtime.config import RuntimeConfig, load_runtime_config


def test_load_runtime_config_yaml(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(
        """
runtime:
  transport: inmemory
  signer: hmac
  enable_websocket: true
  plugin_dirs:
    - plugins
  register_defaults: true
""",
        encoding="utf-8",
    )
    cfg = load_runtime_config(path, apply_env=False)
    assert cfg.transport == "inmemory"
    assert cfg.plugin_dirs == ["plugins"]
    assert cfg.enable_websocket is True


def test_build_runtime_from_config_dict(clock) -> None:
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        clock=clock,
        config={
            "runtime": {
                "signer": "ed25519",
                "ed25519_seed_hex": bytes(range(32)).hex(),
                "ed25519_key_id": "cfg_key",
                "enable_websocket": True,
            }
        },
        apply_env=False,
    )
    assert isinstance(rt.signer, Ed25519Signer)
    assert rt.signer.key_id == "cfg_key"
    assert rt.websocket is not None
    assert rt.config.signer == "ed25519"


def test_runtime_config_from_env(monkeypatch) -> None:
    monkeypatch.setenv("NVS_MCP_SIGNER", "hmac")
    monkeypatch.setenv("NVS_MCP_TRANSPORT", "inmemory")
    monkeypatch.setenv("NVS_MCP_ENABLE_WEBSOCKET", "false")
    monkeypatch.setenv("NVS_MCP_SIGNER_SECRET", "secret")
    monkeypatch.setenv("NVS_MCP_ED25519_SEED_HEX", "00" * 32)
    monkeypatch.setenv("NVS_MCP_ED25519_KEY_ID", "env_key")
    monkeypatch.setenv("HEKB_URL", "http://127.0.0.1:8100")
    monkeypatch.setenv("NVS_MCP_PLUGIN_DIRS", "p1:p2")
    cfg = RuntimeConfig.from_env(RuntimeConfig())
    assert cfg.signer == "hmac"
    assert cfg.enable_websocket is False
    assert cfg.signer_secret == "secret"
    assert cfg.ed25519_key_id == "env_key"
    assert cfg.hekb_url.endswith("8100")
    assert cfg.plugin_dirs == ["p1", "p2"]


def test_minimal_yaml_parser() -> None:
    from nvs_mcp.runtime.config import _parse_minimal_yaml

    data = _parse_minimal_yaml(
        """
# comment
runtime:
  transport: inmemory
  enable_websocket: true
  plugin_dirs:
    - plugins
    - more
  register_defaults: false
"""
    )
    assert data["runtime"]["transport"] == "inmemory"
    assert data["runtime"]["plugin_dirs"] == ["plugins", "more"]
    assert data["runtime"]["register_defaults"] is False
