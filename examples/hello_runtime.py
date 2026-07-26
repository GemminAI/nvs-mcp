#!/usr/bin/env python3
"""5-minute hello: boot the runtime and list READY ports.

Usage:
    python examples/hello_runtime.py
"""

from __future__ import annotations

from _common import dump, make_runtime


def main() -> None:
    runtime = make_runtime()
    discovery = runtime.discover_ports()
    print("NVS-MCP runtime is up.\n")
    print(dump(discovery))
    print(f"\n{len(discovery['available_ports'])} ports registered.")
    print("Next: python examples/discover_ports.py")


if __name__ == "__main__":
    main()
