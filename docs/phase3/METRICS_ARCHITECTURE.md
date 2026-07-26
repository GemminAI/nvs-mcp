# Metrics Architecture

`RuntimeMetrics` is an in-process collector — **no Prometheus dependency**.

| Counter / series | Updated by |
| --- | --- |
| `pipeline_count` | `bind_pipeline` |
| `cancellation_count` | `cancel_pipeline` / `cancel_session` |
| `remote_call_count` | `invoke_remote` |
| `invoke_latency` | `invoke_port` / `invoke_remote` |
| `planner_latency` | `plan_pipeline` |
| `negotiation_latency` | `negotiate_ports` |
| `bind_latency` | `bind_pipeline` |

Snapshot shape:

```json
{
  "pipeline_count": 1,
  "remote_call_count": 2,
  "planner_latency": {"count": 1, "avg_ms": 0.1, "p50_ms": 0.1, "max_ms": 0.1}
}
```

MCP tool: `runtime_metrics`.
