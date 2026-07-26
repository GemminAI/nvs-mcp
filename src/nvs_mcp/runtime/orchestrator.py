"""Runtime orchestrator — discover → inspect → invoke → adapters → result."""

from __future__ import annotations

from typing import Any

from nvs_mcp.abi.dispatch import LABIDispatcher
from nvs_mcp.adapters.hekb_adapter import HEKBAdapter
from nvs_mcp.adapters.hext_adapter import HEXTAdapter
from nvs_mcp.adapters.kernel_adapter import KernelAdapter
from nvs_mcp.adapters.observation_adapter import ObservationAdapter
from nvs_mcp.ports.models import InvokeResult, PortObject, PortStatus
from nvs_mcp.providers.factory import ProviderFactory
from nvs_mcp.registry.port_registry import PortRegistry, PortRegistryError


class RuntimeOrchestrator:
    """NVS-MCP runtime layer only: registry, L-ABI dispatch, MCP-facing ops."""

    def __init__(
        self,
        *,
        registry: PortRegistry,
        providers: ProviderFactory,
        dispatcher: LABIDispatcher | None = None,
        hext: HEXTAdapter | None = None,
        hekb: HEKBAdapter | None = None,
        kernel: KernelAdapter | None = None,
        observation: ObservationAdapter | None = None,
    ) -> None:
        self.registry = registry
        self.providers = providers
        self.dispatcher = dispatcher or LABIDispatcher()
        self.hext = hext or HEXTAdapter()
        self.hekb = hekb or HEKBAdapter()
        self.kernel = kernel or KernelAdapter()
        self.observation = observation or ObservationAdapter(hext=self.hext)

    def discover_ports(self) -> dict[str, Any]:
        return self.registry.discover()

    def inspect_port(self, port_id: str) -> dict[str, Any]:
        port = self.registry.get_port(port_id)
        return self.hext.canonicalize_port(port.to_hext())

    def health_check(self, port_id: str | None = None) -> dict[str, Any]:
        return {
            "registry": self.registry.health_check(port_id),
            "hekb": self.hekb.health(),
            "adapters": {
                "hext": self.hext.backend,
                "hekb": self.hekb.backend,
                "kernel": self.kernel.backend,
                "observation": self.observation.backend,
            },
        }

    async def invoke_port(self, port_id: str, payload: dict[str, Any]) -> InvokeResult:
        port = self.registry.get_port(port_id)
        if port.status in {PortStatus.OFFLINE, PortStatus.MAINTENANCE, PortStatus.ERROR}:
            raise PortRegistryError(f"port {port_id} is not invokable: {port.status.value}")

        self.registry.set_status(port_id, PortStatus.BUSY)
        try:
            prepared = await self._prepare_input(port, payload)
            if port.layer == "L4":
                out_payload = await self.kernel.compute_geometry(prepared)
                provider_name = "nvs_kernel"
            elif port.layer == "L1":
                out_payload = await self.observation.observe(prepared)
                provider_name = "observation"
            elif port.layer == "L3":
                hext_obj = self.hext.wrap_layer_output(
                    layer_type=port.output.type,
                    payload=prepared,
                    provenance={"port_id": port.id},
                )
                hekb_id = self.hekb.put_object(hext_obj)
                out_payload = {**hext_obj, "id": hekb_id, "hekb_id": hekb_id}
                provider_name = "hekb"
            else:
                provider = self.providers.get(port.provider.implementation)
                packet = await self.dispatcher.dispatch(provider, port, prepared)
                out_payload = packet.payload
                provider_name = provider.name

            hext_obj = self.hext.wrap_layer_output(
                layer_type=port.output.type,
                payload=out_payload,
                provenance={
                    "port_id": port.id,
                    "provider": provider_name,
                    "layer": port.layer,
                },
            )
            hekb_id = None
            if port.layer in {"L2", "L3"} or bool(payload.get("persist", True)):
                hekb_id = self.hekb.put_object(hext_obj)

            self.registry.set_status(port_id, PortStatus.READY)
            return InvokeResult(
                port_id=port_id,
                status="OK",
                input=prepared,
                output=out_payload,
                provider=provider_name,
                hext=hext_obj,
                hekb_id=hekb_id,
                metadata={
                    "abi_transport": self.dispatcher.transport_name,
                    "hext_backend": self.hext.backend,
                    "hekb_backend": self.hekb.backend,
                },
            )
        except Exception:
            self.registry.set_status(port_id, PortStatus.ERROR)
            raise

    async def _prepare_input(self, port: PortObject, payload: dict[str, Any]) -> dict[str, Any]:
        if port.layer == "L2" and payload.get("type") != "L1_ObservationObject":
            # L2 expects L1; upgrade raw payloads via Observation/HEXT adapters.
            return await self.observation.observe(payload)
        return payload
