# CBAC Integration Diagram (RFC-0199)

```mermaid
flowchart LR
  Client -->|raw agent_capability_token| MW[AuthorizationMiddleware]
  MW --> CBAC[CBACEngine]
  CBAC -->|verify chain / scopes / TTL| OK{Authorized?}
  OK -->|no| ERR[ERR_AUTHORIZATION_FAILED]
  OK -->|yes| Ops[plan / bind / cancel / observe]
  Ops -->|audit| Plan[execution_plan HEXT]
  Plan -->|root_token_hash / agent_token_hash ONLY| HEKB[HEKBAdapter]
```

## Rules Implemented

- Raw secret never persisted (hash only)
- Scope monotonicity + hop limit (MAX_HOPS=5)
- `C_req <= C_limit`
- Cancel ownership matrix (owner / tenant+pipeline_manage / admin_override)
- Unauthorized bindings rejected at bind time (layer scopes re-checked)
