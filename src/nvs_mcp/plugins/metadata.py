"""Plugin metadata validation."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, ValidationError


SUPPORTED_ABI = {"v1.0-universal", "v1.0-hekb", "v1.0-kernel", "v1.1-x86_64"}


class PluginMetadata(BaseModel):
    plugin_id: str
    port_id: str
    layer: str
    version: str = "1.0.0"
    abi_version: str = "v1.0-universal"
    provider_implementation: str
    capabilities: list[str] = Field(default_factory=list)
    input_type: str
    output_type: str
    input_schema_uri: str | None = None
    output_schema_uri: str | None = None
    name: str | None = None
    entrypoint: str = "create_port"

    def validate_abi(self) -> None:
        if self.abi_version not in SUPPORTED_ABI and not self.abi_version.startswith("v1."):
            raise ValueError(f"unsupported abi_version: {self.abi_version}")


def parse_metadata(data: dict[str, Any]) -> PluginMetadata:
    try:
        meta = PluginMetadata.model_validate(data)
    except ValidationError as exc:
        raise ValueError(f"plugin metadata invalid: {exc}") from exc
    meta.validate_abi()
    return meta
