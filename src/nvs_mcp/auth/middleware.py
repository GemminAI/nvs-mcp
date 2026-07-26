"""Authorization middleware — wraps privileged runtime operations."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar

from nvs_mcp.auth.cbac import AuthorizationError, CBACEngine

T = TypeVar("T")


class AuthorizationMiddleware:
    def __init__(self, cbac: CBACEngine) -> None:
        self._cbac = cbac

    def guard(
        self,
        raw_token: str | None,
        required_scopes: set[str],
        action: Callable[[], T],
    ) -> T:
        if not raw_token:
            raise AuthorizationError("ERR_AUTHORIZATION_FAILED", "missing capability token")
        self._cbac.require_scopes(raw_token, required_scopes)
        return action()

    def extract_token(self, arguments: dict[str, Any]) -> str | None:
        return arguments.get("agent_capability_token")
