"""Port Registry — registration, discovery, and health for L-Ports."""

from __future__ import annotations

import threading
from typing import Any

from nvs_mcp.ports.models import PortObject, PortStatus


class PortRegistryError(LookupError):
    """Raised when a port id is missing or invalid for the requested operation."""


class PortRegistry:
    """Thread-safe in-process registry of L-Port HEXT objects."""

    def __init__(self) -> None:
        self._ports: dict[str, PortObject] = {}
        self._lock = threading.RLock()

    def register_port(self, port: PortObject) -> PortObject:
        with self._lock:
            if not port.id:
                raise ValueError("port.id is required")
            self._ports[port.id] = port.model_copy(deep=True)
            return self._ports[port.id]

    def unregister_port(self, port_id: str) -> PortObject:
        with self._lock:
            try:
                return self._ports.pop(port_id)
            except KeyError as exc:
                raise PortRegistryError(f"unknown port_id: {port_id}") from exc

    def list_ports(self) -> list[PortObject]:
        with self._lock:
            return [p.model_copy(deep=True) for p in self._ports.values()]

    def get_port(self, port_id: str) -> PortObject:
        with self._lock:
            try:
                return self._ports[port_id].model_copy(deep=True)
            except KeyError as exc:
                raise PortRegistryError(f"unknown port_id: {port_id}") from exc

    def set_status(self, port_id: str, status: PortStatus) -> PortObject:
        with self._lock:
            port = self.get_port(port_id)
            port.status = status
            self._ports[port_id] = port
            return port.model_copy(deep=True)

    def health_check(self, port_id: str | None = None) -> dict[str, Any]:
        with self._lock:
            if port_id is not None:
                port = self.get_port(port_id)
                return {
                    "port_id": port.id,
                    "status": port.status.value,
                    "healthy": port.status in {PortStatus.READY, PortStatus.BUSY},
                    "provider": port.provider.implementation,
                }
            ports = self.list_ports()
            return {
                "total": len(ports),
                "by_status": _count_by_status(ports),
                "ports": [
                    {
                        "port_id": p.id,
                        "status": p.status.value,
                        "healthy": p.status in {PortStatus.READY, PortStatus.BUSY},
                    }
                    for p in ports
                ],
            }

    def discover(self) -> dict[str, Any]:
        with self._lock:
            return {
                "available_ports": [p.summary() for p in self.list_ports()],
            }


def _count_by_status(ports: list[PortObject]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for port in ports:
        key = port.status.value
        counts[key] = counts.get(key, 0) + 1
    return counts
