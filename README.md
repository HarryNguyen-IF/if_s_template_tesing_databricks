# Template Project

A Python LangGraph agent template for building AI-powered applications.

## Setup

### Prerequisites
- Python 3.12 or higher
- uv  (Python package manager)

### Installing uv
If you don't have uv installed, install it using:

For mac/ linux
```bash
curl -LsSf https://astral.sh/uv /install.sh | sh
```
For windows:
```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv /install.ps1 | iex"
```

Or using pipx
```bash
pipx install poetry
```
Find more specific instructions [here](https://docs.astral.sh/uv /getting-started/installation/)


### Setting up the Virtual Environment

- To activate the virtual enviroment run
```bash
uv  sync
```

- Run all python commands with `uv  run [command]` instead of `python [command]` to use virtual enviroment.
- Alternatively, run `source .venv/bin/activate` to activate enviroment in shell


## Running the LangGraph Server Locally

This project uses LangGraph CLI with an in-memory runtime for local development and testing.

### Prerequisites
Before running the server, ensure you have:
1. Completed the virtual environment setup above
2. Created a `.env` file with required environment variables (see Configuration section below)
3. A LangSmith API key from https://smith.langchain.com/ (for tracing)

### Configuration

Create your `.env` file from the template:

```bash
cp .env.example .env
```

Then edit `.env` and replace the placeholder values with your actual credentials:
- **LANGSMITH_API_KEY**: Get from https://smith.langchain.com/ (Settings → API Keys)
- **LANGSMITH_PROJECT**: Your project name (e.g., `your_name_local`)
- **AZURE_OPENAI_API_KEY**: Your Azure OpenAI API key
- **AZURE_OPENAI_ENDPOINT**: Your Azure OpenAI endpoint URL
- **AZURE_OPENAI_EASTUS2_KEY**: Your East US 2 region API key (if applicable)
- **AZURE_OPENAI_EASTUS2_ENDPOINT**: Your East US 2 endpoint URL (if applicable)

**Important:**
- Set `LANGSMITH_TRACING=true` (lowercase) for tracing to work correctly
- The `.env` file must be in the same directory as `langgraph.json`
- Never commit your `.env` file to version control (it's already in `.gitignore`)

### Starting the Server

Run the LangGraph development server:

```bash
uv run langgraph dev
```

The server will start and display:
```
Starting LangGraph API server...
- LangSmith tracing: enabled
- Studio UI: http://localhost:2024
- API docs: http://localhost:2024/docs
```

### Accessing the LangGraph Studio

Once the server is running, open your browser to:
- **Studio UI:** http://localhost:2024
- **API Documentation:** http://localhost:2024/docs

The Studio UI provides:
- Visual graph representation
- Interactive testing interface
- Real-time trace viewing
- State inspection tools

### Additional Server Options

Run with custom configuration:

```bash
# Custom port
uv run langgraph dev --port 8000

# Without opening browser automatically
uv run langgraph dev --no-browser

# With debug mode for IDE attachment
uv run langgraph dev --debug-port 5678
```

### Verifying LangSmith Tracing

To verify that LangSmith tracing is working:

1. Start the server with `uv run langgraph dev`
2. Look for `- LangSmith tracing: enabled` in the console output
3. Visit https://smith.langchain.com/
4. Navigate to your project (e.g., "neil_local")
5. Run a test query through the Studio UI
6. Traces should appear in real-time in LangSmith

### Troubleshooting

**Tracing not working:**
- Verify `LANGSMITH_TRACING=true` (lowercase) in `.env`
- Check that your API key is valid and starts with `lsv2_pt_` or `lsv2_sk_`
- Ensure `.env` is referenced in `langgraph.json`: `"env": ".env"`
- Restart the server after changing environment variables

**Graph not loading:**
- Check for import errors in the console output
- Verify all dependencies are installed: `uv install`
- Ensure `langgraph.json` has correct graph path

**Port already in use:**
- Use a different port: `uv run langgraph dev --port 8001`
- Or stop the existing process using port 2024

## Pre-commit Hooks

This project uses pre-commit hooks to ensure code quality and consistency. The hooks run automatically before each commit and include:
- File validators (trailing whitespace, line endings, etc.)
- Python syntax checking
- Code formatting with Ruff
- Linting with Ruff
- Type checking with Pyrefly

### Installing Pre-commit Hooks
After setting up your virtual environment, install the pre-commit hooks:

```bash
uv run pre-commit install --install-hooks
```

This will install both pre-commit and pre-push hooks.

### Running Pre-commit Hooks

The hooks will run automatically when you commit changes. To manually run the hooks:

**Run on all files:**
```bash
uv run pre-commit run --all-files
```

**Run on staged files only:**
```bash
uv run pre-commit run
```

**Run a specific hook:**
```bash
uv run pre-commit run ruff --all-files
```

### Updating Pre-commit Hooks
To update the pre-commit hooks to their latest versions:
```bash
uv run pre-commit autoupdate
```
