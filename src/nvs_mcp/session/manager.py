"""RuntimeSession — pause / resume / cancel with progress tracking."""

from __future__ import annotations

from collections.abc import Callable
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class SessionState(StrEnum):
    CREATED = "CREATED"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"


class RuntimeSession(BaseModel):
    session_id: str
    pipeline_id: str | None = None
    plan_id: str | None = None
    state: SessionState = SessionState.CREATED
    progress: float = 0.0
    current_step: int = 0
    total_steps: int = 0
    checkpoint_id: str | None = None
    detail: dict[str, Any] = Field(default_factory=dict)
    created_ns: int = 0
    updated_ns: int = 0

    def to_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class SessionManager:
    """In-memory session table — DI-injected, no globals."""

    def __init__(self, *, clock: Callable[[], int]) -> None:
        self._clock = clock
        self._sessions: dict[str, RuntimeSession] = {}

    def create(
        self,
        *,
        pipeline_id: str | None = None,
        plan_id: str | None = None,
        total_steps: int = 0,
        detail: dict[str, Any] | None = None,
    ) -> RuntimeSession:
        now = self._clock()
        session = RuntimeSession(
            session_id=f"sess_{uuid4().hex[:10]}",
            pipeline_id=pipeline_id,
            plan_id=plan_id,
            state=SessionState.CREATED,
            total_steps=total_steps,
            detail=dict(detail or {}),
            created_ns=now,
            updated_ns=now,
        )
        self._sessions[session.session_id] = session
        return session

    def get(self, session_id: str) -> RuntimeSession:
        try:
            return self._sessions[session_id]
        except KeyError as exc:
            raise KeyError(f"unknown session: {session_id}") from exc

    def list_sessions(self) -> list[dict[str, Any]]:
        return [s.to_dict() for s in self._sessions.values()]

    def resume(self, session_id: str, *, checkpoint_id: str | None = None) -> dict[str, Any]:
        session = self.get(session_id)
        if session.state == SessionState.CANCELLED:
            raise ValueError("cannot resume cancelled session")
        if session.state == SessionState.COMPLETED:
            raise ValueError("cannot resume completed session")
        session.state = SessionState.RUNNING
        if checkpoint_id:
            session.checkpoint_id = checkpoint_id
        session.updated_ns = self._clock()
        return session.to_dict()

    def pause(self, session_id: str) -> dict[str, Any]:
        session = self.get(session_id)
        if session.state not in {SessionState.RUNNING, SessionState.CREATED}:
            raise ValueError(f"cannot pause session in state {session.state}")
        session.state = SessionState.PAUSED
        session.updated_ns = self._clock()
        return session.to_dict()

    def cancel(self, session_id: str, *, reason: str = "CANCELLED") -> dict[str, Any]:
        session = self.get(session_id)
        session.state = SessionState.CANCELLED
        session.detail["cancel_reason"] = reason
        session.updated_ns = self._clock()
        return session.to_dict()

    def update_progress(
        self,
        session_id: str,
        *,
        current_step: int,
        progress: float | None = None,
        checkpoint_id: str | None = None,
    ) -> dict[str, Any]:
        session = self.get(session_id)
        session.current_step = current_step
        if progress is not None:
            session.progress = max(0.0, min(1.0, progress))
        elif session.total_steps > 0:
            session.progress = min(1.0, current_step / session.total_steps)
        if checkpoint_id:
            session.checkpoint_id = checkpoint_id
        if session.state == SessionState.CREATED:
            session.state = SessionState.RUNNING
        if session.progress >= 1.0:
            session.state = SessionState.COMPLETED
        session.updated_ns = self._clock()
        return session.to_dict()
