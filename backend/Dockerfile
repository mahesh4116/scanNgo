# ─────────────────────────────────────────────────────────────────────────────
# Scan N Go — Production Dockerfile
# Multi-stage build: builder stage + minimal runtime image
# ─────────────────────────────────────────────────────────────────────────────

# ── Stage 1: Builder ──────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Create virtual environment and install dependencies
RUN python -m venv /build/venv && \
    /build/venv/bin/pip install --upgrade pip && \
    /build/venv/bin/pip install --no-cache-dir -r requirements.txt


# ── Stage 2: Runtime ──────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment
COPY --from=builder /build/venv /venv

# Add venv to PATH
ENV PATH="/venv/bin:$PATH"

# Create non-root user
RUN groupadd -r appgroup && \
    useradd -r -g appgroup -d /app appuser

# Copy application files
COPY --chown=appuser:appgroup . .

# Switch to app user
USER appuser

# Expose FastAPI port
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start application
CMD ["/bin/sh", "-c", "/venv/bin/alembic upgrade head && /venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4"]