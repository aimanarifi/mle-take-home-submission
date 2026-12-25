set shell := ["bash", "-euo", "pipefail", "-c"]

default: setup

# Install the producer's dependencies.
setup:
    if command -v uv >/dev/null 2>&1; then uv sync --locked; elif command -v uv.exe >/dev/null 2>&1; then uv.exe sync --locked; else echo "uv was not found; install uv or add it to PATH" >&2; exit 127; fi

# Start Postgres (with pgvector) and RabbitMQ, and wait until both are healthy.
up:
    docker compose up -d --wait

# Stop everything and delete the volumes.
down:
    docker compose down -v

# Replay the registry feed onto the company-events queue.
publish:
    if command -v uv >/dev/null 2>&1; then uv run python -m producer.publish; elif command -v uv.exe >/dev/null 2>&1; then uv.exe run python -m producer.publish; else echo "uv was not found; install uv or add it to PATH" >&2; exit 127; fi
