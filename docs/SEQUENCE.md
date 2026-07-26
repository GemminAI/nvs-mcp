# Sequence Diagram — invoke_port

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant MCP as NVS-MCP Server
    participant Reg as Port Registry
    participant ABI as L-ABI Dispatcher
    participant Prov as Layer Provider
    participant HEXT as HEXTAdapter
    participant HEKB as HEKBAdapter

    Client->>MCP: discover_ports
    MCP->>Reg: discover()
    Reg-->>Client: available_ports[]

    Client->>MCP: inspect_port(port_id)
    MCP->>Reg: get_port()
    Reg-->>Client: HEXT Port Object

    Client->>MCP: invoke_port(port_id, payload)
    MCP->>Reg: set_status(BUSY)
    MCP->>HEXT: prepare/observe if needed
    MCP->>ABI: dispatch(provider, port, payload)
    ABI->>Prov: invoke(payload)
    Prov-->>ABI: output
    ABI-->>MCP: LABIPacket
    MCP->>HEXT: wrap_layer_output()
    MCP->>HEKB: put_object()
    MCP->>Reg: set_status(READY)
    MCP-->>Client: InvokeResult
```
