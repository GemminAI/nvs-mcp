# Session Lifecycle

```mermaid
stateDiagram-v2
  [*] --> CREATED: create()
  CREATED --> RUNNING: resume() / update_progress()
  CREATED --> PAUSED: pause()
  RUNNING --> PAUSED: pause()
  PAUSED --> RUNNING: resume(checkpoint_id?)
  RUNNING --> COMPLETED: progress >= 1.0
  CREATED --> CANCELLED: cancel()
  RUNNING --> CANCELLED: cancel()
  PAUSED --> CANCELLED: cancel()
  COMPLETED --> [*]
  CANCELLED --> [*]
```

`RuntimeSession` tracks:

- `pipeline_id` / `plan_id`
- `progress` / `current_step` / `total_steps`
- optional `checkpoint_id` for resume

Binding a pipeline auto-creates a session and returns `session_id`.
