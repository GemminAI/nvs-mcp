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

## 5-minute scripts

See the [Examples guide](guide/examples.md) and repository
[`examples/`](https://github.com/GemminAI/nvs-mcp/tree/main/examples):

```bash
python examples/hello_runtime.py
python examples/discover_ports.py
python examples/build_pipeline.py
python examples/governance.py
python examples/plugin_example.py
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

Runnable script:
[`examples/invoke_mock_port.py`](https://github.com/GemminAI/nvs-mcp/blob/main/examples/invoke_mock_port.py)
