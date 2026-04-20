# Dockerfile for YouTube Trending Videos Analysis
# Optimized multi-stage build:
# - `runtime` target: slim production image for pipeline execution
# - `dev` target: includes dev dependencies (jupyter/pytest) for local development

FROM python:3.14-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    UV_LINK_MODE=copy

WORKDIR /app


FROM base AS deps-runtime
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock* README.md ./
RUN uv sync --frozen --no-dev --no-install-project || uv sync --no-dev --no-install-project


FROM base AS runtime
ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONPATH=/app

COPY --from=deps-runtime /app/.venv /app/.venv
COPY src/ ./src/
COPY main.py ./
COPY .env.example ./.env.example
COPY ui/ ./ui/

RUN mkdir -p data/raw data/processed data/output && \
    useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app

USER appuser
CMD ["python", "main.py"]


FROM base AS dev
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock* README.md ./
RUN uv sync --frozen || uv sync
COPY src/ ./src/
COPY tests/ ./tests/
COPY main.py ./
COPY .env.example ./.env.example
COPY ui/ ./ui/

RUN mkdir -p data/raw data/processed data/output && \
    useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app

USER appuser
CMD ["uv", "run", "python", "main.py"]
