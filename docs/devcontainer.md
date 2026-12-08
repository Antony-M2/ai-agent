# Dev container

The repository opens in a [dev container](https://containers.dev/) so everyone gets the same tools: Ubuntu 24.04,
[uv](https://docs.astral.sh/uv/) 0.13.13, and Python 3.14 and 3.13 installed by uv.

## Open it

1. Install Docker (Docker Desktop, or Docker Engine on Linux) and VS Code with the
   [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extension.
2. Open the folder in VS Code and choose **Reopen in Container** (or run *Dev Containers: Reopen in Container*).
3. On first start `.devcontainer/post-create.sh` runs once:
   - creates `.env` from `.env.example` if it does not exist (add your API key to it);
   - `uv sync --locked` for the hub CLI;
   - `uv run hub sync`: creates all 50 agents' `.venv` folders exactly as pinned in their `uv.lock` files.
     The first run downloads about 2 GB of packages; set `HUB_SYNC=none` to skip it and sync agents
     one by one (`uv run hub sync sql-analyst`).

## Stop it

`"shutdownAction": "stopContainer"` is set, so **closing the VS Code window stops the container**; nothing is left
running. Reopening the folder starts the same container again, keeping the environments and caches.

## What is in it

| File | Purpose |
|---|---|
| [`.devcontainer/Dockerfile`](../.devcontainer/Dockerfile) | Base image, uv (pinned) from Astral's image, `sqlite3`, Python 3.14 + 3.13 |
| [`.devcontainer/devcontainer.json`](../.devcontainer/devcontainer.json) | Lifecycle, environment, VS Code extensions, port 8765 |
| [`.devcontainer/post-create.sh`](../.devcontainer/post-create.sh) | One-time setup described above |

- **uv cache** is `.cache/uv` inside the workspace (git-ignored), on the same filesystem as the agents' `.venv`
  folders, so uv hard-links packages instead of copying them. The 50 environments then take far less disk.
- **Extensions:** Python, Python Debugger, Pylance, Ruff, Even Better TOML, YAML. Editor settings (Ruff format and
  import sorting on save) and the debug configurations are in `.vscode/`, so they also apply outside the
  container: see [debugging.md](debugging.md).
- **Port 8765** is forwarded for the MCP server's HTTP transport:
  `cd agents/mcp/mcp-tools-server && uv run mcp-tools-server-serve --transport http`.
- **Secrets** stay in `.env` in your workspace. The container does not bake them into the image.

## Without the container

Everything also works on the host with only uv installed: `uv` downloads the right Python versions itself.
