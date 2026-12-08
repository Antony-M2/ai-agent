# Debugging in VS Code

`.vscode/launch.json` has ready-made debug configurations. Open **Run and Debug** (Ctrl+Shift+D / Cmd+Shift+D),
pick a configuration, press F5, and choose the agent from the list VS Code shows. Breakpoints work in the
agent's code (`agent.py`, its tests) and in the shared driver and tools under `packages/agentkit`.

Every agent runs with **its own** interpreter (`agents/<framework>/<agent>/.venv`), so create it first:
`uv run hub sync <agent>` (the dev container does this for all agents when it is created).

| Configuration | What it runs | Asks for |
|---|---|---|
| Agent: run a prompt | `<agent> run "<prompt>"`, like `uv run <agent> run` | agent, prompt (empty = the agent's example) |
| Agent: show its LLM settings | `<agent> config`: provider, model, tier, fallbacks | agent |
| Agent: offline tests | `pytest -m "not llm" -k <filter>` in the agent folder | agent, test filter (empty = all) |
| Agent: end-to-end LLM test | `pytest -m llm` (calls the real LLM) | agent |
| agentkit: command | `agentkit config` / `models` / `doctor` | command |
| agentkit: unit tests / live tool tests | `pytest -m "not live"` / `pytest -m live` in `packages/agentkit` | test filter |
| MCP tools server (HTTP, port 8765) | the FastMCP server with the HTTP transport; connect a client to `http://127.0.0.1:8765/mcp` | — |
| hub: command | `hub list` / `docs` / `scaffold` | command |
| Python: current file | the open file with the selected interpreter | — |

## How it works

- The agent list in `launch.json` is generated from `catalog.toml` by `uv run hub scaffold` (edit
  `hub/templates.py`, not the JSON). CI fails if it is out of date.
- For "run a prompt", VS Code starts [`.vscode/run_agent.py`](../.vscode/run_agent.py) with the agent's
  interpreter and the agent folder as the working directory. It calls the agent's console script from its
  `pyproject.toml`, exactly as `uv run <agent>` would.
- The API key and settings come from `.env` as usual (agentkit finds it by walking up from the working directory).
- `justMyCode` is on, so stepping stays in this repository's code. Set it to `false` in a configuration to
  step into LangGraph, CrewAI or any other framework.
- On Windows (without the dev container) the configurations use `.venv\Scripts\python.exe` automatically.

## Tips

- Set `LOG_LEVEL=DEBUG` in `.env` to see framework logs and which model or fallback served each call.
- For a stable model during a session, pin one: `SQL_ANALYST_LLM_MODEL=gemini-3.5-flash-lite`.
- To edit one agent with full IntelliSense, run *Python: Select Interpreter* and choose that agent's `.venv`.
