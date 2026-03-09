# Template Project

A Python LangGraph agent template for building AI-powered applications.

## Setup

### Prerequisites
- Python 3.12 or higher
- `uv` (Python package manager)

### Install uv

If you do not have `uv`, install it with one of the following:

macOS/Linux:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Using `pipx`:
```bash
pipx install uv
```

More options are documented in the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/).

### Bootstrap the Development Environment

Run the setup script from the repository root:

```bash
python scripts/setup_dev.py
```

If your environment does not provide `python`, use `python3 scripts/setup_dev.py`.

The setup script will:
- Sync dependencies with `uv sync`
- Install git hooks for `pre-commit`, `pre-push`, and `commit-msg`
- Install hook environments (`--install-hooks`)

Manual fallback:
```bash
uv sync
uv run pre-commit install --install-hooks -t pre-commit -t pre-push -t commit-msg
```

After setup, run Python tooling with `uv run <command>` (or activate `.venv` manually if preferred).

## Running the LangGraph Server Locally

This project uses LangGraph CLI with an in-memory runtime for local development and testing.

### Prerequisites
Before running the server, ensure you have:
1. Completed setup above
2. Created a `.env` file with required environment variables (see Configuration section below)
3. A LangSmith API key from https://smith.langchain.com/ (for tracing)

### Configuration

Create your `.env` file from the template:

```bash
cp .env.example .env
```

Then edit `.env` and replace the placeholder values with your actual credentials:
- **LANGSMITH_API_KEY**: Get from https://smith.langchain.com/ (Settings -> API Keys)
- **LANGSMITH_PROJECT**: Your project name (e.g., `your_name_local`)
- **AZURE_OPENAI_API_KEY**: Your Azure OpenAI API key
- **AZURE_OPENAI_ENDPOINT**: Your Azure OpenAI endpoint URL

Important:
- Set `LANGSMITH_TRACING=true` (lowercase) for tracing to work correctly
- The `.env` file must be in the same directory as `langgraph.json`
- Never commit your `.env` file (already covered by `.gitignore`)

### Start the Server

```bash
uv run langgraph dev
```

### Access LangGraph Studio

Once running:
- Studio UI: http://localhost:2024
- API Docs: http://localhost:2024/docs

### Additional Server Options

```bash
# Custom port
uv run langgraph dev --port 8000

# Do not open browser automatically
uv run langgraph dev --no-browser

# Enable debug port for IDE attachment
uv run langgraph dev --debug-port 5678
```

### Verify LangSmith Tracing

1. Start the server with `uv run langgraph dev`
2. Confirm `LangSmith tracing: enabled` in console output
3. Open https://smith.langchain.com/
4. Navigate to your project
5. Run a test query in Studio
6. Confirm traces appear in LangSmith

### Troubleshooting

Tracing not working:
- Verify `LANGSMITH_TRACING=true` in `.env`
- Check that your API key is valid and starts with `lsv2_pt_` or `lsv2_sk_`
- Ensure `.env` is referenced in `langgraph.json` (`"env": ".env"`)
- Restart the server after changing environment variables

Graph not loading:
- Check for import errors in console output
- Verify dependencies are synced: `uv sync`
- Ensure `langgraph.json` graph path is correct

Port already in use:
- Use another port: `uv run langgraph dev --port 8001`
- Stop the existing process using port 2024

## Pre-commit Hooks

This project uses pre-commit hooks to enforce code quality before commits and pushes.

### Hook Installation

Hooks are installed automatically when you run:

```bash
python scripts/setup_dev.py
```

Manual hook install command:

```bash
uv run pre-commit install --install-hooks -t pre-commit -t pre-push -t commit-msg
```

### Run Hooks Manually

Run all files:
```bash
uv run pre-commit run --all-files
```

Run staged files:
```bash
uv run pre-commit run
```

Run a specific hook:
```bash
uv run pre-commit run ruff --all-files
```

Run pre-push stage hooks:
```bash
uv run pre-commit run --hook-stage pre-push --all-files
```

### Update Hook Versions

```bash
uv run pre-commit autoupdate
```
