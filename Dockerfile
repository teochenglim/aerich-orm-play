FROM python:3.12-slim

# Install postgresql-client for psql in entrypoint.sh
RUN apt-get update && apt-get install -y --no-install-recommends postgresql-client && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app

# Install dependencies (cached layer — only re-runs when pyproject.toml changes)
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev

# Copy source
COPY app/ ./app/
COPY migrations/ ./migrations/
COPY k8s/ ./k8s/
COPY scripts/ ./scripts/

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
