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
3. Databricks CLI auth configured locally with a named profile, or container service-principal credentials configured for deployment

### Configuration

Create your `.env` file from the template:

```bash
cp .env.example .env
```

Then edit `.env` and replace the placeholder values with your actual credentials:
- **AZURE_OPENAI_API_KEY**: Your Azure OpenAI API key
- **AZURE_OPENAI_ENDPOINT**: Your Azure OpenAI endpoint URL
- **MLFLOW_TRACKING_URI**: Use `databricks://<profile-name>` for local development, or `databricks` for container deployments
- **EXPERIMENT_NAME**: Your Databricks MLflow experiment path (for example `/Users/your.name/weather-graph`)
- **DATABRICKS_WAREHOUSE_ID**: Your Databricks SQL warehouse ID
- **DATABRICKS_CONFIG_PROFILE**: Your named Databricks CLI profile for local development

Important:
- Local development must authenticate with a named Databricks CLI profile before startup:
  `databricks auth login --host <your-workspace-url> --profile <profile-name>`
- Set `DATABRICKS_CONFIG_PROFILE=<profile-name>` in `.env` for local development
- Set `MLFLOW_TRACKING_URI=databricks://<profile-name>` in `.env` for local development
- Container/runtime deployments must set `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, and `DATABRICKS_CLIENT_SECRET`
- Set `MLFLOW_TRACKING_URI=databricks` for container/runtime deployments
- `LANGSMITH_TRACING=false` by default in the template; teams may opt in later by setting it to `true` and adding LangSmith credentials
- Databricks tracing is required even if LangSmith is also enabled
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

### Verify Databricks Tracing

1. Start the server with `uv run langgraph dev`
2. Confirm the server starts without import-time tracing errors
3. Open your Databricks MLflow experiment
4. Navigate to the experiment configured in `EXPERIMENT_NAME`
5. Run a test query in Studio
6. Confirm traces appear in Databricks

### Troubleshooting

Tracing not working:
- Verify `MLFLOW_TRACKING_URI=databricks://<profile-name>` for local development or `MLFLOW_TRACKING_URI=databricks` for container deployments
- Verify `EXPERIMENT_NAME` is set to a valid Databricks MLflow experiment path
- For local development, run `databricks auth login --host <your-workspace-url> --profile <profile-name>` and confirm `.env` sets `DATABRICKS_CONFIG_PROFILE=<profile-name>`
- For container deployments, verify `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, and `DATABRICKS_CLIENT_SECRET` are all present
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
