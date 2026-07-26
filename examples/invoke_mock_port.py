#!/usr/bin/env python3
"""Minimal example: discover → inspect → invoke L2_Mock."""

from __future__ import annotations

import asyncio
import json

from nvs_mcp.runtime import build_runtime


async def main() -> None:
    runtime = build_runtime()
    print("=== discover_ports ===")
    print(json.dumps(runtime.discover_ports(), indent=2))

    print("=== inspect_port(L2_Mock) ===")
    print(json.dumps(runtime.inspect_port("L2_Mock"), indent=2))

    print("=== invoke_port(L2_Mock) ===")
    result = await runtime.invoke_port(
        "L2_Mock",
        {
            "type": "L1_ObservationObject",
            "raw_data": "deploy the service and check logs",
            "source": "terminal",
        },
    )
    print(json.dumps(result.model_dump(mode="json"), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
