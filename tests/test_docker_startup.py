"""Docker compose configuration smoke tests (no daemon required)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_exists() -> None:
    assert (ROOT / "Dockerfile").is_file()
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "python -m nvs_mcp" in text or 'python", "-m", "nvs_mcp"' in text


def test_compose_defines_nvs_mcp_service() -> None:
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "nvs-mcp:" in compose
    assert "build:" in compose
    assert "healthcheck:" in compose
