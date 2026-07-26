"""Distributed Runtime foundation (RFC-NVS-0203) — interfaces only."""

from nvs_mcp.distributed.remote_port import RemotePort
from nvs_mcp.distributed.remote_registry import NodeAnnounce, RemoteRegistry
from nvs_mcp.distributed.transport import BudgetContext, DistributedTransport, InProcessTransport
from nvs_mcp.distributed.virtual_proxy import VirtualPortProxy

__all__ = [
    "BudgetContext",
    "DistributedTransport",
    "InProcessTransport",
    "NodeAnnounce",
    "RemotePort",
    "RemoteRegistry",
    "VirtualPortProxy",
]
