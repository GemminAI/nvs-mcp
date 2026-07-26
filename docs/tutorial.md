# Tutorial — 5 minutes

This tutorial uses **offline mocks**. No API keys, HEKB daemon, or Kernel required.

## 1. Install

```bash
git clone https://github.com/GemminAI/nvs-mcp.git
cd nvs-mcp
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## 2. Hello runtime

```bash
python examples/hello_runtime.py
```

You should see READY ports such as `L2_Mock`, `L3_HEKB`, `L4_Kernel`.

## 3. Discover and inspect

```bash
python examples/discover_ports.py
```

Inspect returns a HEXT Port Object (`type: port`).

## 4. Build a pipeline

```bash
python examples/build_pipeline.py
```

Flow:

```
plan_pipeline → bind_pipeline → observe_pipeline → unbind_pipeline
```

The planner searches the **Capability Graph** (no hardcoded route list).

## 5. Governance

```bash
python examples/governance.py
```

Shows that audit objects store **token hashes only**, and that cancel produces a
`partial_execution_outcome` via the HEKB adapter.

## 6. Plugins

```bash
python examples/plugin_example.py
```

Hot-loads `L2_PluginSample` from the test fixture plugin, then unloads it.

## What you learned

| Concept | Where |
| --- | --- |
| Layer Discovery | `hello_runtime` / `discover_ports` |
| Capability Graph | `discover_ports` |
| DLNP plan/bind/observe | `build_pipeline` |
| CBAC + governance | `governance` |
| Plugin loader | `plugin_example` |

Next: [Examples catalog](guide/examples.md) · [Architecture](guide/architecture.md) · [FAQ](faq.md)
