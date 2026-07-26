# L-ABI Design

L-ABI は **固定された実行時規約**。Transport は交換可能。

## Packet (JSON projection)

```json
{
  "hext_id": "optional-content-id",
  "timestamp_ns": 0,
  "payload": {},
  "meta": {"transport": "json"}
}
```

C-ABI 対応（将来）:

```c
typedef struct {
    uint8_t  hext_id[32];
    uint64_t timestamp_ns;
    uint32_t payload_length;
    const uint8_t* payload;
} nvs_labi_packet_t;
```

## Transport Roadmap

| Transport | Status |
|---|---|
| JSON | **Implemented (v1)** |
| FlatBuffers | Planned |
| gRPC | Planned |
| IPC / Unix Domain Socket | Planned |
| C ABI FFI | Planned |

`Transport` 抽象 (`encode` / `decode`) を差し替えるだけで ABI 契約は維持されます。
