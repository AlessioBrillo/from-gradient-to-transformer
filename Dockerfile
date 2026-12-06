# Reproduce the record without installing anything on the host:
#   docker build -t fgt .
#   docker run --rm fgt                              # verify-claims: every number has its manifest
#   docker run --rm fgt make reproduce-quick         # rungs 1 to 6 smoke run, CPU, about 20-30 minutes
# The image holds the pinned environment (uv.lock, all extras: the same one the pipeline uses)
# and the repository at build time. It is large (about 8 GB) because uv.lock resolves the CUDA wheels.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
RUN apt-get update -q && apt-get install -y -q --no-install-recommends make git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /repo
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --all-extras --no-install-project
COPY . .

CMD ["make", "verify-claims"]
