# Dockerfile for YouTube Trending Videos Analysis
# Python 3.14 with uv package manager

FROM python:3.14-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    UV_SYSTEM_PYTHON=1

# Set working directory
WORKDIR /app

# Install uv package manager
RUN pip install --no-cache-dir uv

# Copy dependency files first (for better caching)
COPY pyproject.toml uv.lock* ./

# Install dependencies using uv
RUN uv sync --frozen || uv sync

# Copy project source code
COPY src/ ./src/
COPY main.py ./
COPY .env.example ./.env.example

# Create data directories
RUN mkdir -p data/raw data/processed data/output

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

# Default command (runs in demo mode without API key)
CMD ["uv", "run", "python", "main.py"]
