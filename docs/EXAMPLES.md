# Examples

## Python API

```python
import asyncio
from nvs_mcp.runtime import build_runtime

async def main():
    rt = build_runtime()
    print(rt.discover_ports())
    print(rt.inspect_port("L2_Mock"))
    result = await rt.invoke_port(
        "L2_Mock",
        {
            "type": "L1_ObservationObject",
            "raw_data": "deploy the service and check logs",
            "source": "terminal",
        },
    )
    print(result.model_dump())

asyncio.run(main())
```

## MCP Tool Payloads

### discover_ports

```json
{}
```

Response:

```json
{
  "available_ports": [
    {"port_id": "L2_OpenAI", "layer": "L2", "status": "READY"}
  ]
}
```

### inspect_port

```json
{"port_id": "L2_OpenAI"}
```

### invoke_port

```json
{
  "port_id": "L2_OpenAI",
  "payload": {
    "type": "L1_ObservationObject",
    "raw_data": "deploy the service and check logs",
    "source": "terminal"
  }
}
```

Runnable script: [`examples/invoke_mock_port.py`](../examples/invoke_mock_port.py)
