# Existing Asset Reuse Inventory

| Asset | Path | How NVS-MCP uses it |
|---|---|---|
| HEXT Standard / XSD | `/Users/tomonam3/hext` | Normative reference; schema URIs |
| Semantic Annotator | `/Users/tomonam3/semantic-annotator` | `HEXTAdapter` → `annotate()` / validation |
| HEKB Core SDK | `/Users/tomonam3/nvs-platform-runtime/hekb-core/python` | `HEKBAdapter` → `HekbClient` / `KnowledgeStore` |
| Observation Runtime | `/Users/tomonam3/sensos/services/observation-runtime` | `ObservationAdapter` HTTP |
| NVS-Kernel | `/Users/tomonam3/nvs-platform-runtime/nvs-kernel` | `KernelAdapter` HTTP (geometry deferred) |
| Runtime providers pattern | `/Users/tomonam3/nvs-platform-runtime/runtime/providers` | Same Interface First pattern |
| Existing MCP style | `/Users/tomonam3/nvs-platform-runtime/runtime/mcp` | stdio MCP Server structure |
| Validation Protocol | `/Users/tomonam3/nvs-platform-runtime/Validation Protocol.md` | Spec reference only |

**Reimplemented: none** of HEXT / HEKB / NVS-Kernel cores.
