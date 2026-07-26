# Checkpoint Flow

```mermaid
sequenceDiagram
  participant App
  participant Session as SessionManager
  participant CK as CheckpointManager
  participant HEKB as HEKBAdapter

  App->>Session: pause(session_id)
  App->>CK: save_checkpoint(session_id, state)
  CK->>CK: build HEXT type=checkpoint
  CK->>HEKB: put_object(hext)
  HEKB-->>CK: content_id
  CK-->>App: checkpoint_id + content_id
  App->>Session: resume(session_id, checkpoint_id)
  App->>CK: restore_checkpoint(checkpoint_id)
  CK->>HEKB: get_object(content_id)
  HEKB-->>App: hext state
```

- Checkpoint payloads are **HEXT objects** (`type: checkpoint`).
- Storage is delegated to **HEKBAdapter** (offline blob fallback in tests).
- `MockCheckpointStore` is available for unit tests without HEKB.
