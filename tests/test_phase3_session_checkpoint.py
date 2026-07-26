"""Phase 3.5–3.6 — RuntimeSession + CheckpointManager."""

from __future__ import annotations

from nvs_mcp.checkpoint import CheckpointManager, MockCheckpointStore
from nvs_mcp.providers.factory import build_default_provider_factory
from nvs_mcp.registry.port_registry import PortRegistry
from nvs_mcp.runtime.bootstrap import build_runtime
from nvs_mcp.session import SessionManager, SessionState


def test_session_pause_resume_cancel(clock) -> None:
    mgr = SessionManager(clock=clock)
    session = mgr.create(pipeline_id="pipe_1", plan_id="plan_1", total_steps=4)
    assert session.state == SessionState.CREATED

    paused = mgr.pause(session.session_id)
    assert paused["state"] == SessionState.PAUSED

    resumed = mgr.resume(session.session_id, checkpoint_id="ckpt_x")
    assert resumed["state"] == SessionState.RUNNING
    assert resumed["checkpoint_id"] == "ckpt_x"

    progress = mgr.update_progress(session.session_id, current_step=2)
    assert progress["progress"] == 0.5

    cancelled = mgr.cancel(session.session_id, reason="USER")
    assert cancelled["state"] == SessionState.CANCELLED


def test_checkpoint_save_restore_list(clock) -> None:
    store = MockCheckpointStore()
    mgr = CheckpointManager(store=store, clock=clock)
    saved = mgr.save_checkpoint(
        session_id="sess_1",
        pipeline_id="pipe_1",
        step=2,
        state={"cursor": 2, "partial": True},
    )
    assert saved["checkpoint_id"].startswith("ckpt_")
    assert saved["hext"]["type"] == "checkpoint"

    restored = mgr.restore_checkpoint(saved["checkpoint_id"])
    assert restored["hext"]["state"]["cursor"] == 2

    listed = mgr.list_checkpoints(session_id="sess_1")
    assert len(listed) == 1


def test_runtime_checkpoint_via_hekb_adapter(clock) -> None:
    rt = build_runtime(
        registry=PortRegistry(),
        providers=build_default_provider_factory(),
        register_defaults=True,
        clock=clock,
    )
    session = rt.create_session({"pipeline_id": "pipe_demo", "total_steps": 3})
    saved = rt.save_checkpoint(
        {
            "session_id": session["session_id"],
            "pipeline_id": "pipe_demo",
            "step": 1,
            "state": {"ok": True},
        }
    )
    restored = rt.restore_checkpoint(saved["checkpoint_id"])
    assert restored["hext"]["type"] == "checkpoint"
    assert rt.list_checkpoints({"session_id": session["session_id"]})["checkpoints"]
