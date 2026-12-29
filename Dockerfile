
FROM python:3.14-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends git && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock README.md ./

COPY src/ ./src/

RUN uv sync --locked --no-dev

COPY test.py ./

RUN mkdir -p /app/sample_repo /app/reports

CMD ["/app/.venv/bin/python", "test.py"]
