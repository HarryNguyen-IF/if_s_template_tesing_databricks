# Developer Guide

This guide defines the standard development workflow, tooling, and quality checks for this repository.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Tools](#development-tools)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Testing](#testing)
- [Dependency Management](#dependency-management)
- [Commit Standards](#commit-standards)
- [Troubleshooting](#troubleshooting)
- [Additional Resources](#additional-resources)

## Getting Started

### Prerequisites

- Python 3.12+
- `uv`
- Git

### Initial Setup

```bash
# Clone and enter repo
git clone <repository-url>
cd <if_cc_project_name>

# Bootstrap dependencies and git hooks
python scripts/setup_dev.py

# Verify setup
uv run pre-commit run --all-files
```

If your shell does not provide `python`, use `python3 scripts/setup_dev.py`.

Manual fallback:
```bash
uv sync
uv run pre-commit install --install-hooks -t pre-commit -t pre-push -t commit-msg
```

## Development Tools

### Ruff (Formatter + Linter)

Purpose:
- Formatting
- Linting
- Import sorting

Configuration:
- `pyproject.toml` -> `[tool.ruff]`

Commands:
```bash
uv run ruff format .
uv run ruff check --fix .
uv run ruff check .
```

### Pyrefly (Type Checking)

Purpose:
- Primary type checker

Configuration:
- `pyproject.toml` -> `[tool.pyrefly]`

Commands:
```bash
uv run pyrefly check
```

### Bandit (Security Scan)

Purpose:
- Static security checks for Python code

Configuration:
- `pyproject.toml` -> `[tool.bandit]`

Commands:
```bash
uv run bandit -c pyproject.toml -r template_project
```

### Commitizen (Commit + Versioning Workflow)

Purpose:
- Conventional commit workflow
- Version bumping

Configuration:
- `pyproject.toml` -> `[tool.commitizen]`

Commands:
```bash
uv run cz commit
uv run cz bump
uv run cz bump --dry-run
uv run cz bump --increment MAJOR
uv run cz bump --increment MINOR
uv run cz bump --increment PATCH
```

## Pre-commit Hooks

Hooks are configured in `.pre-commit-config.yaml` and installed automatically by `scripts/setup_dev.py`.

### Hook Stages

#### pre-commit

Runs fast checks before commit:
- File validators
- `uv-lock` check
- Python syntax checks
- Notebook output stripping
- Ruff formatting/linting
- Pyrefly type checking
- Unit tests

#### pre-push

Runs broader checks before push:
- Bandit security scan
- Integration tests

#### commit-msg

Runs commit message validation:
- Commitizen conventional commit checks

### Manual Hook Commands

```bash
# Run pre-commit hooks across all files
uv run pre-commit run --all-files

# Run only pre-push hooks
uv run pre-commit run --hook-stage pre-push --all-files

# Run one hook
uv run pre-commit run ruff --all-files

# Update hook versions
uv run pre-commit autoupdate
```

## Testing

### Test Markers

- `unit` for fast isolated tests
- `integration` for broader component tests
- `e2e` for end-to-end flows

### Test Commands

```bash
uv run pytest
uv run pytest -m unit
uv run pytest -m integration
uv run pytest -n auto
uv run pytest --cov=template_project --cov-report=html
uv run pytest tests/unit_tests/test_configurations.py
uv run pytest -v
uv run pytest -x
```

Coverage outputs:
- `coverage/html/index.html`
- `coverage/coverage.xml`
- `coverage/coverage.json`

## Dependency Management

```bash
# Add production dependency
uv add package-name

# Add development dependency
uv add --dev package-name

# Update dependency graph and resync environment
uv lock --upgrade
uv sync

# Show dependency tree
uv tree

# Export requirements file
uv export --format requirements.txt --output-file requirements.txt
```

## Commit Standards

All commits should follow [Conventional Commits](https://www.conventionalcommits.org/).

Examples:
```bash
git commit -m "feat: add <feature> capability"
git commit -m "fix(utils): handle missing Azure credentials"
git commit -m "docs: update local setup steps"
```

Interactive conventional commit:
```bash
uv run cz commit
```

## Troubleshooting

### Hook installation issues

Reinstall hooks:
```bash
uv run pre-commit install --install-hooks -t pre-commit -t pre-push -t commit-msg
```

### Formatting/lint failures

```bash
uv run ruff format .
uv run ruff check --fix .
```

### Type check failures

```bash
uv run pyrefly check
```

### Test failures

```bash
uv run pytest -m unit -v
uv run pytest tests/unit_tests/test_file.py::test_function -v
uv run pytest -m integration -v
```

### Lock or environment mismatch

```bash
uv lock
uv sync
```

## Additional Resources

- [uv Documentation](https://docs.astral.sh/uv/)
- [Pre-commit Documentation](https://pre-commit.com/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Pyrefly Documentation](https://pyrefly.org/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
