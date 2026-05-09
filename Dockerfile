FROM ghcr.io/astral-sh/uv:python3.10-bookworm-slim

WORKDIR /docker_nornir_mcp

RUN mkdir -p /docker_nornir_mcp/logs

ADD . /docker_nornir_mcp

RUN uv sync --frozen

CMD ["uv", "run", "runbook.py"]