"""Adapter layer — existing systems are called, never rewritten."""

from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.adapters.hext_adapter import HEXTAdapter
from nvs_mcp.adapters.kernel_adapter import KernelAdapter
from nvs_mcp.adapters.observation_adapter import ObservationAdapter

__all__ = ["HEKBAdapter", "HEXTAdapter", "KernelAdapter", "ObservationAdapter"]
