#!/usr/bin/env python3
"""Phase 3 — session + checkpoint save/restore via HEKBAdapter offline store."""

from __future__ import annotations

import json

from _common import make_runtime


def main() -> None:
    rt = make_runtime()
    session = rt.create_session({"pipeline_id": "pipe_demo", "total_steps": 3})
    print("session:", json.dumps(session, indent=2))

    rt.pause_session({"session_id": session["session_id"]})
    saved = rt.save_checkpoint(
        {
            "session_id": session["session_id"],
            "pipeline_id": "pipe_demo",
            "step": 1,
            "state": {"cursor": 1, "note": "paused mid-pipeline"},
        }
    )
    print("saved:", json.dumps({k: saved[k] for k in ("checkpoint_id", "content_id", "step")}, indent=2))

    resumed = rt.resume_session(
        {
            "session_id": session["session_id"],
            "checkpoint_id": saved["checkpoint_id"],
        }
    )
    print("resumed:", json.dumps(resumed, indent=2))

    restored = rt.restore_checkpoint(saved["checkpoint_id"])
    print("restored state:", json.dumps(restored["hext"]["state"], indent=2))
    print("list:", json.dumps(rt.list_checkpoints({"session_id": session["session_id"]}), indent=2))


if __name__ == "__main__":
    main()
