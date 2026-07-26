# L-Port Design

Port 自体は **HEXT Object (`type: port`)** です。

## Required Fields

| Field | Description |
|---|---|
| `type` | 常に `port` |
| `id` | 例: `L2_OpenAI` |
| `layer` | `L0`…`L7` |
| `version` | SemVer |
| `input` | `{type, schema_uri}` |
| `output` | `{type, schema_uri}` |
| `capabilities` | 文字列配列 |
| `provider` | `{implementation, abi_version}` — DI キー |
| `status` | `READY` / `BUSY` / `OFFLINE` / `ERROR` / `MAINTENANCE` |

## Port Registry API

```python
register_port(port)
unregister_port(port_id)
list_ports()
get_port(port_id)
health_check(port_id=None)
discover()  # → {"available_ports":[...]}
```

## Default Ports (v1.0)

- `L1_Observation`
- `L2_OpenAI` / `L2_Claude` / `L2_Gemini` / `L2_Local` / `L2_Mock`
- `L3_HEKB`
- `L4_Kernel`（計算は Kernel へ委譲）
