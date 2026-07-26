"""Negotiation Engine — ABI / schema / transport / capability / version matching."""

from __future__ import annotations

from collections.abc import Callable
from uuid import uuid4

from nvs_mcp.auth.cbac import AuthorizationError, CBACEngine, LAYER_SCOPE
from nvs_mcp.negotiation.models import NegotiationRequest, NegotiationResult, NegotiationStatus
from nvs_mcp.ports.models import PortObject, PortStatus
from nvs_mcp.registry.port_registry import PortRegistry


class NegotiationEngine:
    def __init__(
        self,
        *,
        registry: PortRegistry,
        cbac: CBACEngine,
        clock: Callable[[], int],
        default_transport: str = "json",
        default_data_format: str = "application/hext+json",
    ) -> None:
        self._registry = registry
        self._cbac = cbac
        self._clock = clock
        self._default_transport = default_transport
        self._default_data_format = default_data_format
        self._sessions: dict[str, NegotiationResult] = {}

    def negotiate_ports(self, request: NegotiationRequest) -> NegotiationResult:
        try:
            source = self._registry.get_port(request.source_port_id)
            target = self._registry.get_port(request.target_port_id)
        except Exception as exc:
            return NegotiationResult(
                status=NegotiationStatus.FAILED,
                reason=str(exc),
            )

        if request.agent_capability_token:
            try:
                needed = {LAYER_SCOPE.get(target.layer, f"scope:{target.layer}_execute")}
                self._cbac.require_scopes(request.agent_capability_token, needed)
            except AuthorizationError as exc:
                return NegotiationResult(
                    status=NegotiationStatus.FAILED,
                    reason=exc.message,
                    unmet_requirements=exc.unmet,
                )

        if target.status in {PortStatus.OFFLINE, PortStatus.ERROR, PortStatus.MAINTENANCE}:
            return NegotiationResult(
                status=NegotiationStatus.FAILED,
                reason=f"target status {target.status.value}",
            )

        # Schema / type compatibility: source.output → target.input
        if source.output.type != target.input.type:
            return NegotiationResult(
                status=NegotiationStatus.INCOMPATIBLE,
                reason=(
                    f"schema mismatch: {source.output.type} -> {target.input.type}"
                ),
                unmet_requirements=["schema"],
            )

        # ABI version matching
        target_abi = target.provider.abi_version
        acceptable = request.acceptable_abi_versions or [target_abi, "v1.0-universal"]
        if target_abi not in acceptable and "v1.0-universal" not in acceptable:
            # allow universal wildcard if either side speaks it
            if target_abi != "v1.0-universal":
                return NegotiationResult(
                    status=NegotiationStatus.INCOMPATIBLE,
                    reason=f"ABI incompatible: {target_abi}",
                    unmet_requirements=["abi_version"],
                )
        chosen_abi = target_abi if target_abi in acceptable else "v1.0-universal"

        # Capability matching
        missing_caps = [c for c in request.required_capabilities if c not in target.capabilities]
        if missing_caps:
            return NegotiationResult(
                status=NegotiationStatus.INCOMPATIBLE,
                reason="required capabilities missing",
                unmet_requirements=missing_caps,
            )

        # Transport negotiation
        transports = request.acceptable_transports or [self._default_transport]
        if self._default_transport not in transports:
            return NegotiationResult(
                status=NegotiationStatus.INCOMPATIBLE,
                reason="no common transport",
                unmet_requirements=["transport"],
            )

        formats = request.acceptable_data_formats or [self._default_data_format]
        if self._default_data_format not in formats:
            return NegotiationResult(
                status=NegotiationStatus.INCOMPATIBLE,
                reason="no common data format",
                unmet_requirements=["data_format"],
            )

        result = NegotiationResult(
            status=NegotiationStatus.NEGOTIATED,
            compatible_abi_version=chosen_abi,
            data_format=self._default_data_format,
            transport=self._default_transport,
            transformation_required=False,
            negotiation_id=f"neg_{uuid4().hex[:8]}",
            ttl_seconds=3600,
        )
        assert result.negotiation_id is not None
        self._sessions[result.negotiation_id] = result
        return result

    def are_compatible(self, source: PortObject, target: PortObject) -> bool:
        req = NegotiationRequest(
            source_port_id=source.id,
            target_port_id=target.id,
            acceptable_abi_versions=[target.provider.abi_version, "v1.0-universal"],
        )
        # bypass registry fetch by temporarily ensuring both registered
        return self.negotiate_ports(req).status == NegotiationStatus.NEGOTIATED
