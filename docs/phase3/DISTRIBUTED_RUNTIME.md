# Distributed Runtime Diagram

```mermaid
graph TD
  App[Application] --> RT[SensOSRuntime]
  RT --> LR[Local PortRegistry]
  RT --> RR[RemoteRegistry]
  RT --> TP[DistributedTransport]
  RR --> RP[RemotePort descriptors]
  RT --> VP[VirtualPortProxy]
  VP --> TP
  TP --> FR[FakeRemoteRuntime / peer]
  RT --> CG[CapabilityGraph Global DAG]
  LR --> CG
  RR --> CG
  CG --> PL[PipelinePlanner]
  PL -->|local / remote / hybrid| Plan[ExecutionPlan]
```

## Discovery merge

```
discover_remote_ports() =
  local.discover()  ∪  remote.list_remote_ports()
  (local wins on duplicate port_id)
```

## Invoke path

```
invoke_remote(port_id, payload)
  → RemoteRegistry.get_remote_port
  → VirtualPortProxy.invoke_async
  → DistributedTransport.send(endpoint, packet, budget)
```

Reference test transport: `InMemoryTransport` (alias: `InProcessTransport`).
