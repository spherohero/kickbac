# Build context: repository root. Runtime dependencies come from uv.lock with hashes.
FROM ghcr.io/astral-sh/uv:0.9-python3.12-bookworm-slim AS build
WORKDIR /build
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv export --locked --no-dev --no-emit-project --format requirements.txt --output-file requirements.txt \
    && uv venv --python /usr/local/bin/python3.12 /venv \
    && uv pip sync --python /venv/bin/python --require-hashes requirements.txt

FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH=/venv/bin:$PATH
COPY --from=build /venv /venv
COPY backend/kickbac /app/backend/kickbac
COPY backend/migrations /app/backend/migrations
COPY deploy/ubuntu/backup_sqlite.py /app/backup_sqlite.py
WORKDIR /app/backend
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "kickbac.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-proxy-headers", "--no-access-log", "--no-server-header"]
