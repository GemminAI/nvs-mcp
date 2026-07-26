# Final Deliverables — NVS-MCP v1.0

## Repository Tree

```
nvs-mcp/
├── Dockerfile
├── docker-compose.yml
├── README.md
├── pyproject.toml
├── schemas/lport.schema.json
├── src/nvs_mcp/
│   ├── abi/          # L-ABI (JSON transport, dispatcher)
│   ├── adapters/     # HEXT / HEKB / Kernel / Observation
│   ├── mcp/          # MCP Server + tools
│   ├── ports/        # PortObject (HEXT type: port)
│   ├── providers/    # DI + Mock/OpenAI/Claude/Gemini/Local
│   ├── registry/     # Port Registry
│   └── runtime/      # Orchestrator + bootstrap
├── tests/            # Registry/Discovery/Invoke/Adapters/MCP/Docker
├── examples/
└── docs/
```

## Architecture / Class / Sequence

- Architecture: `docs/ARCHITECTURE.md`
- Class Diagram: `docs/CLASS_DIAGRAM.md`
- Sequence Diagram: `docs/SEQUENCE.md`

## Port Registry Design

`PortRegistry` provides `register_port` / `unregister_port` / `list_ports` / `get_port` / `health_check` / `discover`.
Ports are `PortObject` (HEXT `type: port`) with status lifecycle.

## L-ABI Design

Fixed ABI packet (`LABIPacket`) + swappable `Transport`. JSON implemented; FlatBuffers/gRPC/IPC/C-ABI planned.

## MCP Tool List

| Tool | Purpose |
|---|---|
| `discover_ports` | Layer Discovery |
| `inspect_port` | HEXT Port Object |
| `invoke_port` | L-ABI invoke |
| `health_check` | Runtime/port health |

## Adapter List

| Adapter | Delegates to |
|---|---|
| `HEXTAdapter` | HEXT Standard / semantic-annotator |
| `HEKBAdapter` | hekb SDK / hekbd |
| `KernelAdapter` | NVS-Kernel HTTP |
| `ObservationAdapter` | Observation Runtime / HEXT |

## Docker

```bash
docker compose up --build
```

- Service `nvs-mcp` starts healthy and prints discovery inventory.
- Stdio MCP: `docker compose run --rm nvs-mcp-stdio`

## Test Results

```
19 passed
```

Coverage areas: Registry, Discovery, Invoke, HEXT Conversion, Mock Provider, Adapters, MCP Server, Docker Startup, L-ABI.

## Unimplemented (TODO)

See `docs/TODO.md` — Geometry/Curvature/Risk/EMA/Safety are Kernel non-goals; FlatBuffers/gRPC/C-ABI transports planned.

## Existing Asset Reuse

See `docs/REUSE.md`.
