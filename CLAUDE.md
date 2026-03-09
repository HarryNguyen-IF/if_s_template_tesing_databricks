# Agent Notes

## LangGraph Dev Server

When an agent needs to start the local LangGraph dev server for debugging or
endpoint testing, prefer structured logs written to a file instead of relying
only on terminal output.

- Set `LOG_JSON=true` when starting `uv run langgraph dev`.
- Filter the output to JSON-only lines before writing to
  `.langgraph_api/dev-server.jsonl`.
- Prefer `--no-browser` and `--no-reload` for stable local debugging runs.
- After startup, inspect `.langgraph_api/dev-server.jsonl` directly with tools
  such as `tail`, `rg`, or `jq` instead of depending on PTY output.

Recommended command:

```bash
LOG_JSON=true uv run langgraph dev --no-browser --no-reload --host 127.0.0.1 --port 2024 2>&1 | rg --line-buffered '^\{' > .langgraph_api/dev-server.jsonl
```

Notes:

- This command overwrites `.langgraph_api/dev-server.jsonl` on each run because
  it uses `>`.
- Use `>>` instead if you explicitly want to append.
- `rg --line-buffered` is required so JSON log lines are written immediately
  instead of waiting for the pipe buffer to fill.

Useful queries:

```bash
# Confirm the server finished startup
jq -c 'select(.event | strings | test("Application started up")) | {timestamp, level, event}' .langgraph_api/dev-server.jsonl
```

```bash
# Show warnings and errors only
jq -c 'select(.level == "warning" or .level == "error") | {timestamp, level, logger, event}' .langgraph_api/dev-server.jsonl
```

```bash
# Show graph-specific events
jq -c 'select(.graph_id == "example_graph") | {timestamp, level, logger, event, langgraph_node}' .langgraph_api/dev-server.jsonl
```

```bash
# Show events for a specific node
jq -c 'select(.langgraph_node == "agent") | {timestamp, level, event}' .langgraph_api/dev-server.jsonl
```
