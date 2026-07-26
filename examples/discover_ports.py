#!/usr/bin/env python3
"""Discover ports, then inspect one HEXT Port Object.

Usage:
    python examples/discover_ports.py
"""

from __future__ import annotations

from _common import dump, make_runtime


def main() -> None:
    runtime = make_runtime()

    print("=== discover_ports ===")
    discovery = runtime.discover_ports()
    for port in discovery["available_ports"]:
        print(f"  {port['port_id']:16}  layer={port['layer']}  status={port['status']}")

    port_id = "L2_Mock"
    print(f"\n=== inspect_port({port_id}) ===")
    print(dump(runtime.inspect_port(port_id)))

    print("\n=== capability graph (summary) ===")
    graph = runtime.get_capability_graph()
    print(f"  nodes={graph['node_count']}  edges={graph['edge_count']}")
    print("Next: python examples/build_pipeline.py")


if __name__ == "__main__":
    main()
