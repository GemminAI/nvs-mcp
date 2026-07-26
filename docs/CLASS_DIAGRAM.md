# Class Diagram

```mermaid
classDiagram
    class PortRegistry {
        +register_port(port)
        +unregister_port(id)
        +list_ports()
        +get_port(id)
        +health_check(id)
        +discover()
    }
    class PortObject {
        +type
        +id
        +layer
        +input
        +output
        +capabilities
        +provider
        +status
    }
    class ProviderFactory {
        +register(key, builder)
        +get(implementation) LayerProvider
    }
    class LayerProvider {
        <<interface>>
        +name
        +invoke(payload, port)
    }
    class LABIDispatcher {
        +dispatch(provider, port, payload)
    }
    class Transport {
        <<interface>>
        +encode(packet)
        +decode(bytes)
    }
    class RuntimeOrchestrator {
        +discover_ports()
        +inspect_port(id)
        +invoke_port(id, payload)
    }
    class HEXTAdapter
    class HEKBAdapter
    class KernelAdapter
    class ObservationAdapter

    PortRegistry o-- PortObject
    RuntimeOrchestrator --> PortRegistry
    RuntimeOrchestrator --> ProviderFactory
    RuntimeOrchestrator --> LABIDispatcher
    ProviderFactory --> LayerProvider
    LABIDispatcher --> Transport
    LABIDispatcher --> LayerProvider
    RuntimeOrchestrator --> HEXTAdapter
    RuntimeOrchestrator --> HEKBAdapter
    RuntimeOrchestrator --> KernelAdapter
    RuntimeOrchestrator --> ObservationAdapter
    LayerProvider <|-- MockProvider
    LayerProvider <|-- OpenAIProvider
    LayerProvider <|-- ClaudeProvider
    LayerProvider <|-- GeminiProvider
    LayerProvider <|-- LocalProvider
    Transport <|-- JSONTransport
```
