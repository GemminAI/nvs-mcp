# Planner Sequence Diagram

```mermaid
sequenceDiagram
    participant Agent
    participant Runtime as SensOSRuntime
    participant CBAC
    participant Graph as CapabilityGraph
    participant Planner
    participant Gov as Governance
    participant HEKB as HEKBAdapter

    Agent->>Runtime: plan_pipeline(goal, constraints, token)
    Runtime->>CBAC: verify_token + budget cap
    Runtime->>Graph: adjacency()
    Runtime->>Planner: search DAG paths
    Planner->>Planner: rank by optimization_preference
    Runtime->>CBAC: require layer scopes
    Runtime->>Gov: build execution_plan HEXT
    Gov->>HEKB: put_object(execution_plan)
    Gov-->>Agent: plan_id + steps + content_address
```
