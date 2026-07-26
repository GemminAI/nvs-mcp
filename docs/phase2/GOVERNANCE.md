# Governance Diagram (RFC-0202)

```mermaid
flowchart TB
  Plan[ExecutionPlan HEXT] --> Admit[Admission Control]
  Admit --> Quota[QuotaEngine concurrency + cost]
  Quota -->|429 path| Reject[ERR_QUOTA_EXCEEDED]
  Quota --> Bind[Pipeline BOUND]
  Bind --> Budget[Execution Budget max_latency / max_cost_units]
  Budget -->|exceed / cancel| Cancel[cancel_pipeline]
  Cancel --> Partial[partial_execution_outcome HEXT]
  Partial --> HEKB[HEKBAdapter store]
  Plan --> HEKB
```

Controls: Execution Budget, Quota, Admission, Cancellation, Cost Units, Audit, Partial Outcome
