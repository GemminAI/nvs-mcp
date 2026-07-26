# Examples — 5 minutes to a working runtime

All examples run **offline** (mock providers, fixed clock, no API keys).

```bash
# from repository root
python -m venv .venv && source .venv/bin/activate
pip install -e .

python examples/hello_runtime.py
python examples/discover_ports.py
python examples/build_pipeline.py
python examples/governance.py
python examples/plugin_example.py
python examples/remote_runtime.py
python examples/checkpoint.py
python examples/websocket_events.py
```

| Script | What you learn |
| --- | --- |
| `hello_runtime.py` | Boot runtime + list READY ports |
| `discover_ports.py` | Discover / inspect / Capability Graph |
| `build_pipeline.py` | Plan → bind → observe → unbind |
| `governance.py` | CBAC audit hash + cancel / partial outcome |
| `plugin_example.py` | Hot-load / unload an L-Port plugin |
| `invoke_mock_port.py` | Async invoke via L-ABI (Phase 1) |
| `remote_runtime.py` | Remote Registry + invoke_remote (Phase 3) |
| `checkpoint.py` | Session pause/resume + checkpoint HEXT |
| `websocket_events.py` | WebSocketBridge fan-out (SSE unchanged) |

Kernel geometry and live HEKB are **not required** for these demos.
Adapters fall back to offline / deferred modes so the runtime itself is usable alone.
