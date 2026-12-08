#!/usr/bin/env bash
# One-time setup after the dev container is created.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example - add your API key(s) to it."
fi

uv sync --locked             # the hub CLI (root project)
if [ "${HUB_SYNC:-all}" != "none" ]; then
  uv run hub sync            # every agent's .venv, exactly as pinned in its uv.lock
fi
uv run --directory packages/agentkit agentkit config || true

echo
echo "Ready. Try:  uv run hub list   |   uv run hub run research-assistant"
