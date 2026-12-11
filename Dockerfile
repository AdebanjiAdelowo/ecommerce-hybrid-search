FROM ghcr.io/astral-sh/uv:0.11.16 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
ENV PYTHONUNBUFFERED=1 UV_PYTHON_DOWNLOADS=never PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY pyproject.toml uv.lock ./
ARG NEURAL=0
RUN if [ "$NEURAL" = "1" ]; then uv sync --locked --no-dev --extra neural; else uv sync --locked --no-dev; fi
COPY search search
COPY configs configs
RUN useradd --create-home search
USER search
EXPOSE 8000
CMD ["uvicorn", "search.api:app", "--host", "0.0.0.0", "--port", "8000", "--limit-concurrency", "16", "--no-access-log"]
