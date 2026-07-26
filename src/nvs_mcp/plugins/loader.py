"""Dynamic Plugin Loader — hot load / unload into Port Registry."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

from nvs_mcp.events.bus import EventBus
from nvs_mcp.events.types import EventType
from nvs_mcp.plugins.metadata import PluginMetadata, parse_metadata
from nvs_mcp.ports.models import PortIOContract, PortObject, PortProviderRef, PortStatus
from nvs_mcp.providers.factory import ProviderFactory
from nvs_mcp.registry.port_registry import PortRegistry


class PluginLoader:
    def __init__(
        self,
        *,
        registry: PortRegistry,
        providers: ProviderFactory,
        events: EventBus,
        plugin_dirs: list[Path] | None = None,
    ) -> None:
        self._registry = registry
        self._providers = providers
        self._events = events
        self._plugin_dirs = plugin_dirs or []
        self._loaded: dict[str, dict[str, Any]] = {}

    def discover(self) -> list[Path]:
        found: list[Path] = []
        for root in self._plugin_dirs:
            if not root.exists():
                continue
            for meta_path in root.rglob("plugin.json"):
                found.append(meta_path.parent)
        return sorted(found)

    def load_all(self) -> list[str]:
        ids = []
        for path in self.discover():
            ids.append(self.load_plugin(path))
        return ids

    def load_plugin(self, plugin_dir: Path | str) -> str:
        plugin_dir = Path(plugin_dir)
        meta = parse_metadata(json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8")))
        module = self._import_module(plugin_dir, meta)
        entry = getattr(module, meta.entrypoint, None)
        if entry is None:
            raise ValueError(f"entrypoint {meta.entrypoint} missing in {plugin_dir}")

        # Optional provider registration from plugin
        provider_factory = getattr(module, "create_provider", None)
        if provider_factory is not None:
            self._providers.register(meta.provider_implementation, provider_factory)

        port = PortObject(
            id=meta.port_id,
            layer=meta.layer,
            name=meta.name or meta.port_id,
            version=meta.version,
            input=PortIOContract(type=meta.input_type, schema_uri=meta.input_schema_uri),
            output=PortIOContract(type=meta.output_type, schema_uri=meta.output_schema_uri),
            capabilities=list(meta.capabilities),
            provider=PortProviderRef(
                implementation=meta.provider_implementation,
                abi_version=meta.abi_version,
            ),
            status=PortStatus.READY,
        )
        # Allow plugin to customize port
        customized = entry(port)
        if isinstance(customized, PortObject):
            port = customized

        self._registry.register_port(port)
        self._loaded[meta.plugin_id] = {
            "meta": meta,
            "module": module,
            "path": str(plugin_dir),
            "port_id": port.id,
        }
        self._events.publish(
            EventType.PORT_REGISTERED,
            {"port_id": port.id, "plugin_id": meta.plugin_id},
        )
        self._events.publish(
            EventType.TOPOLOGY_CHANGED,
            {"reason": "plugin_loaded", "plugin_id": meta.plugin_id},
        )
        return meta.plugin_id

    def unload_plugin(self, plugin_id: str) -> dict[str, Any]:
        info = self._loaded.pop(plugin_id, None)
        if info is None:
            raise KeyError(f"unknown plugin_id: {plugin_id}")
        port_id = info["port_id"]
        self._registry.unregister_port(port_id)
        module_name = getattr(info["module"], "__name__", None)
        if module_name and module_name in sys.modules:
            del sys.modules[module_name]
        self._events.publish(
            EventType.PORT_OFFLINE,
            {"port_id": port_id, "plugin_id": plugin_id},
        )
        self._events.publish(
            EventType.TOPOLOGY_CHANGED,
            {"reason": "plugin_unloaded", "plugin_id": plugin_id},
        )
        return {"plugin_id": plugin_id, "port_id": port_id, "status": "UNLOADED"}

    def list_loaded(self) -> list[dict[str, Any]]:
        return [
            {
                "plugin_id": pid,
                "port_id": info["port_id"],
                "path": info["path"],
                "abi_version": info["meta"].abi_version,
            }
            for pid, info in self._loaded.items()
        ]

    def _import_module(self, plugin_dir: Path, meta: PluginMetadata) -> ModuleType:
        module_path = plugin_dir / "plugin.py"
        if not module_path.exists():
            raise FileNotFoundError(f"plugin.py missing in {plugin_dir}")
        mod_name = f"nvs_mcp_plugin_{meta.plugin_id}"
        spec = importlib.util.spec_from_file_location(mod_name, module_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"cannot load plugin module from {module_path}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[mod_name] = module
        spec.loader.exec_module(module)
        return module
