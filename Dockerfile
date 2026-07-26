# NVS-MCP Runtime — Layer Port / L-ABI / MCP Server
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    HEKB_URL=http://hekbd:8100 \
    NVS_KERNEL_URL=http://nvs-kernel:8000 \
    OBSERVATION_RUNTIME_URL=http://observation-runtime:8090

COPY pyproject.toml README.md ./
COPY src ./src
COPY schemas ./schemas

RUN pip install --no-cache-dir -e ".[dev]"

EXPOSE 8765

# Default: MCP stdio (compose may override with health/demo command)
CMD ["python", "-m", "nvs_mcp"]
