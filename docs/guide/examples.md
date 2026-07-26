# Examples

Runnable scripts live in the repository [`examples/`](https://github.com/GemminAI/nvs-mcp/tree/main/examples) directory.

```bash
pip install -e .
python examples/hello_runtime.py
python examples/discover_ports.py
python examples/build_pipeline.py
python examples/governance.py
python examples/plugin_example.py
```

| Script | Description |
| --- | --- |
| `hello_runtime.py` | Boot runtime, print READY ports |
| `discover_ports.py` | Discover + inspect + graph summary |
| `build_pipeline.py` | Plan → bind → observe → unbind |
| `governance.py` | Audit hash + cancel / partial outcome |
| `plugin_example.py` | Hot-load / unload sample plugin |
| `invoke_mock_port.py` | Async L-ABI invoke of `L2_Mock` |
| `remote_runtime.py` | Remote Registry + invoke_remote |
| `checkpoint.py` | Session pause/resume + checkpoint HEXT |
| `websocket_events.py` | WebSocketBridge fan-out |

All demos are deterministic and offline. Shared helpers are in `examples/_common.py`.

See also the in-repo guide: [`examples/README.md`](https://github.com/GemminAI/nvs-mcp/blob/main/examples/README.md).
