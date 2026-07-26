#!/usr/bin/env python3
"""Hot-load and unload a sample L-Port plugin.

Usage:
    python examples/plugin_example.py
"""

from __future__ import annotations

from pathlib import Path

from _common import dump, make_runtime

PLUGIN = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "plugins"
    / "sample_l2_plugin"
)


def main() -> None:
    runtime = make_runtime()
    before = {p["port_id"] for p in runtime.discover_ports()["available_ports"]}

    print(f"=== load_plugin({PLUGIN.name}) ===")
    plugin_id = runtime.plugins.load_plugin(PLUGIN)
    print(f"  loaded plugin_id={plugin_id}")

    after = {p["port_id"] for p in runtime.discover_ports()["available_ports"]}
    print(f"  new ports: {sorted(after - before)}")
    print("\n=== inspect_port(L2_PluginSample) ===")
    print(dump(runtime.inspect_port("L2_PluginSample")))

    print("\n=== unload_plugin ===")
    print(dump(runtime.plugins.unload_plugin(plugin_id)))

    events = [e.type.value for e in runtime.events.history()]
    print("\n=== related events ===")
    for name in ("PORT_REGISTERED", "PORT_OFFLINE", "TOPOLOGY_CHANGED"):
        print(f"  {name}: {'yes' if name in events else 'no'}")

    print("\nDone. You now have a 5-minute tour of NVS-MCP.")


if __name__ == "__main__":
    main()
