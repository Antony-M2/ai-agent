# Dev container for the AI Agent Hub: Ubuntu + uv. uv installs the pinned Python versions (3.14, and 3.13 for
# CrewAI) itself, so the image needs no system Python.
FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04

# uv/uvx from Astral's official image, pinned to an exact release.
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /usr/local/bin/

# sqlite3 CLI for inspecting the agents' local databases.
RUN apt-get update \
    && apt-get install -y --no-install-recommends sqlite3 \
    && rm -rf /var/lib/apt/lists/*

USER vscode
ENV UV_PYTHON_INSTALL_DIR=/home/vscode/.local/share/uv/python \
    UV_PYTHON_PREFERENCE=only-managed
RUN uv python install 3.14 3.13
