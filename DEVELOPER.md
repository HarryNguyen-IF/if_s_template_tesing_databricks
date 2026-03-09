# Developer Guide

This guide covers the development workflow, tooling, and quality standards for the Template Project project.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Tools](#development-tools)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Testing](#testing)
- [Code Quality Standards](#code-quality-standards)
- [Commit Standards](#commit-standards)
- [Common Commands](#common-commands)
- [Troubleshooting](#troubleshooting)

## Getting Started

### Prerequisites

- Python 3.12+
- Poetry (Python dependency management)
- Git

### Initial Setup

```bash
# Clone the repository
git clone <repository-url>
cd <if_cc_project_name>

# Install dependencies (including dev dependencies)
poetry install

# Install pre-commit hooks
poetry run pre-commit install --install-hooks -t pre-commit -t pre-push -t commit-msg

# Verify setup
poetry run pre-commit run --all-files
```

## Development Tools

This project uses a comprehensive suite of tools to maintain code quality, security, and consistency.

### Code Formatting and Linting

#### Ruff (Primary Linter & Formatter)

**Purpose:** Fast Python linter and formatter (replaces Black, isort, flake8, and more)

**Configuration:** `pyproject.toml` → `[tool.ruff]`

**Key Features:**
- Line length: 88 characters (Black-compatible)
- Import sorting (isort rules)
- Async/await best practices (critical for LangGraph)
- Performance optimizations
- Type checking compatibility

**Run manually:**
```bash
# Format code
poetry run ruff format .

# Lint and auto-fix issues
poetry run ruff check --fix .

# Check without fixing
poetry run ruff check .
```

### Type Checking

#### Pyrefly (Primary Type Checker)

**Purpose:** Fast type checker optimized for large codebases

**Configuration:** `pyproject.toml` → `[tool.pyrefly]`

**Run manually:**
```bash
poetry run pyrefly typecheck
```

#### Mypy (Backup Type Checker)

**Purpose:** Traditional Python type checker for comprehensive validation (pre-push only)

**Configuration:** `pyproject.toml` → `[tool.mypy]`

**Key Settings:**
- Python version: 3.12
- Lenient mode (start), can be tightened over time
- Ignores missing imports for external libraries (langgraph, langchain, etc.)

**Run manually:**
```bash
poetry run mypy template_project
```

### Security Scanning

#### Bandit

**Purpose:** Security vulnerability scanner for Python code

**Configuration:** `pyproject.toml` → `[tool.bandit]`

**Key Settings:**
- Severity: Medium and above
- Confidence: Medium and above
- Excludes: tests, .venv, prompts

**Run manually:**
```bash
poetry run bandit -c pyproject.toml -r template_project
```

#### Safety

**Purpose:** Dependency vulnerability scanner

**Run manually:**
```bash
poetry run safety check
```

### Documentation Quality

#### Pydocstyle

**Purpose:** Docstring style checker

**Configuration:** `pyproject.toml` → `[tool.pydocstyle]`

**Convention:** Google-style docstrings

**Example:**
```python
def my_function(param1: str, param2: int) -> bool:
    """Short one-line summary.

    Longer description if needed. Explain the function's purpose,
    behavior, and any important details.

    Args:
        param1: Description of param1.
        param2: Description of param2.

    Returns:
        Description of return value.

    Raises:
        ValueError: When and why this is raised.
    """
    pass
```

**Run manually:**
```bash
poetry run pydocstyle template_project
```

#### Darglint

**Purpose:** Validates docstrings match function signatures

**Configuration:** `pyproject.toml` → `[tool.darglint]`

**Run manually:**
```bash
poetry run darglint template_project/**/*.py
```

### Commit Standards

#### Commitizen

**Purpose:** Enforces conventional commit messages and automates versioning

**Configuration:** `pyproject.toml` → `[tool.commitizen]`

**Commit Message Format:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature (bumps MINOR version)
- `fix`: Bug fix (bumps PATCH version)
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring (bumps PATCH version)
- `perf`: Performance improvements (bumps PATCH version)
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `ci`: CI/CD changes

**Examples:**
```bash
feat(graph): add new <feature> node
fix(utils): correct model loading for Azure OpenAI
docs: update README with deployment instructions
test(unit): add tests for configuration enums
```

**Bump version:**
```bash
poetry run cz bump
```

## Pre-commit Hooks

Pre-commit hooks run automatically at different stages of the git workflow.

### Hook Stages

#### Pre-commit (Fast Checks - ~10-30 seconds)

Runs on every `git commit`:

1. **File Validators**
   - Trim trailing whitespace
   - Fix end-of-file issues
   - Check YAML/TOML/JSON syntax
   - Check for large files (>1MB)
   - Check for merge conflicts
   - Fix line endings

2. **Python Syntax**
   - Validate Python AST
   - Check docstring placement
   - Detect debug statements
   - Check builtin literals

3. **Notebook Cleanup**
   - Strip Jupyter notebook outputs

4. **Formatting & Linting**
   - Ruff format (auto-fix)
   - Ruff linter (auto-fix)

5. **Docstring Linting**
   - Pydocstyle (Google convention)

6. **Type Checking**
   - Pyrefly (fast type check)

7. **Unit Tests**
   - Run all unit tests with pytest

#### Pre-push (Comprehensive Checks - ~1-5 minutes)

Runs on `git push`:

1. **Security Scanning**
   - Bandit (code security issues)

2. **Type Checking Backup**
   - Mypy (comprehensive type check)

3. **Integration Tests**
   - Run all integration tests with pytest

#### Commit-msg

Runs after writing commit message:

1. **Commit Message Validation**
   - Commitizen (conventional commits)

### Managing Pre-commit Hooks

**Skip all hooks (not recommended):**
```bash
git commit --no-verify -m "message"
git push --no-verify
```

**Skip specific hook:**
```bash
SKIP=pytest-unit git commit -m "message"
SKIP=bandit git push
```

**Run hooks manually:**
```bash
# Run all pre-commit hooks
poetry run pre-commit run --all-files

# Run specific hook
poetry run pre-commit run ruff --all-files
poetry run pre-commit run pytest-unit --all-files

# Run pre-push hooks
poetry run pre-commit run --hook-stage pre-push --all-files
```

**Update hook versions:**
```bash
poetry run pre-commit autoupdate
```

## Testing

### Test Structure

```
tests/
├── __init__.py
├── unit_tests/          # Fast, isolated tests
│   └── __init__.py
└── integration_tests/   # Slower, external dependency tests
    └── __init__.py
```

### Test Markers

Use pytest markers to categorize tests:

```python
import pytest

@pytest.mark.unit
def test_configuration_enum():
    """Unit test example."""
    assert True

@pytest.mark.integration
async def test_graph_execution():
    """Integration test example."""
    assert True
```

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run only unit tests
poetry run pytest -m unit

# Run only integration tests
poetry run pytest -m integration

# Run with coverage
poetry run pytest --cov=template_project --cov-report=html

# Run in parallel (faster)
poetry run pytest -n auto

# Run specific test file
poetry run pytest tests/unit_tests/test_configurations.py

# Run with verbose output
poetry run pytest -v

# Stop on first failure
poetry run pytest -x
```

### Test Configuration

**Configuration:** `pyproject.toml` → `[tool.pytest.ini_options]`

**Coverage Configuration:** `pyproject.toml` → `[tool.coverage.*]`

**Coverage Reports:**
- HTML: `coverage/html/index.html`
- XML: `coverage/coverage.xml`
- JSON: `coverage/coverage.json`

### Writing Tests

#### Unit Test Example

```python
import pytest
from template_project.configurations import ModelProviderEnum

@pytest.mark.unit
def test_model_provider_enum():
    """Test ModelProviderEnum has expected values."""
    assert ModelProviderEnum.AZURE_OPENAI == "azure_openai"
    assert ModelProviderEnum.OPENAI == "openai"
```

#### Async Integration Test Example

```python
import pytest
from template_project.example_graph.graph import create_graph

@pytest.mark.integration
async def test_graph_invocation():
    """Test graph can be invoked successfully."""
    graph = create_graph()
    result = await graph.ainvoke({"messages": [{"role": "user", "content": "Hello"}]})
    assert result is not None
    assert "messages" in result
```

## Code Quality Standards

### File Organization

```
project_name/
├── __init__.py              # Package initialization
├── configurations.py        # Configuration classes and enums
├── example_graph/           # Graph implementations
│   ├── __init__.py
│   └── graph.py
└── utils/                   # Utility modules
    ├── __init__.py
    └── langgraph_utils.py
```

### Code Style

- **Line length:** 88 characters
- **Imports:** Sorted by isort rules (stdlib → third-party → first-party → local)
- **Quotes:** Double quotes for strings
- **Indentation:** 4 spaces
- **Type hints:** Use where beneficial, not required everywhere initially

### Docstring Requirements

- **Public modules:** Should have module docstring (D100)
- **Public classes:** Must have docstring (D101)
- **Public functions:** Must have docstring with Args/Returns sections
- **Format:** Google-style
- **Summary line:** One line, on the same line as opening quotes

### Type Checking

- Type hints encouraged for public APIs
- Use `typing` module for complex types
- Pyrefly runs on every commit
- Mypy runs on pre-push for deeper validation

## Commit Standards

### Conventional Commits

All commits must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification.

**Structure:**
```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Examples:**

```bash
# Simple feature
git commit -m "feat: add <feature> capability"

# Feature with scope
git commit -m "feat(graph): implement approval workflow node"

# Bug fix with body
git commit -m "fix(utils): handle missing Azure credentials

Previously, the code would crash when Azure credentials were not found.
Now it raises a clear error message with instructions."

# Breaking change
git commit -m "feat(api)!: change response format to include metadata

BREAKING CHANGE: API responses now include a metadata field."
```

### Version Bumping

Commitizen automatically determines version bumps:

- `feat` → MINOR version bump (0.1.0 → 0.2.0)
- `fix` → PATCH version bump (0.1.0 → 0.1.1)
- `perf` → PATCH version bump
- `refactor` → PATCH version bump

```bash
# Bump version and update CHANGELOG
poetry run cz bump

# Dry run (preview changes)
poetry run cz bump --dry-run

# Manual version bump
poetry run cz bump --increment MAJOR
poetry run cz bump --increment MINOR
poetry run cz bump --increment PATCH
```

## Common Commands

### Development Workflow

```bash
# Start development server
poetry run langgraph dev

# Run tests before commit
poetry run pytest -m unit

# Format and lint
poetry run ruff format . && poetry run ruff check --fix .

# Type check
poetry run pyrefly typecheck

# Security scan
poetry run bandit -c pyproject.toml -r template_project

# Run all quality checks
poetry run pre-commit run --all-files
```

### Dependency Management

```bash
# Add production dependency
poetry add package-name

# Add development dependency
poetry add --group dev package-name

# Update dependencies
poetry update

# Show dependency tree
poetry show --tree

# Export requirements
poetry export -f requirements.txt --output requirements.txt
```

### Git Workflow

```bash
# Standard commit (runs pre-commit hooks)
git add .
git commit -m "feat: add new feature"

# Push (runs pre-push hooks)
git push

# Create a conventional commit interactively
poetry run cz commit
```

## Troubleshooting

### Pre-commit Hook Failures

**Issue:** Ruff format/lint fails
```bash
# Fix automatically
poetry run ruff format .
poetry run ruff check --fix .
git add .
git commit -m "style: apply ruff formatting"
```

**Issue:** Pydocstyle failures
```bash
# Add missing docstrings in Google format
# Then commit changes
```

**Issue:** Pyrefly/Mypy type errors
```bash
# Add type hints or add type: ignore comments
# For external libraries, add to mypy overrides in pyproject.toml
```

**Issue:** Unit tests fail
```bash
# Run tests locally with verbose output
poetry run pytest -m unit -v

# Run specific failing test
poetry run pytest tests/unit_tests/test_file.py::test_function -v

# Skip tests temporarily (not recommended)
SKIP=pytest-unit git commit -m "message"
```

**Issue:** Integration tests fail on pre-push
```bash
# Run integration tests locally
poetry run pytest -m integration -v

# Skip if external services unavailable (not recommended)
git push --no-verify
```

**Issue:** Bandit security warnings
```bash
# Fix the security issue if legitimate
# Or add # nosec comment with justification
# Or skip specific test in pyproject.toml [tool.bandit] skips

# Example:
password = "hardcoded"  # nosec B105 - test fixture only
```

**Issue:** Commit message validation fails
```bash
# Use conventional commit format
# Or use interactive commit
poetry run cz commit

# Or fix and recommit
git commit --amend -m "feat: proper commit message"
```

### Common Errors

**Poetry lock file out of sync:**
```bash
poetry lock
poetry install
```

**Pre-commit hooks not running:**
```bash
poetry run pre-commit install --install-hooks -t pre-commit -t pre-push -t commit-msg
```

**Coverage directory errors:**
```bash
mkdir -p coverage
```

**Module import errors in tests:**
```bash
# Ensure PYTHONPATH includes project root
poetry run pytest
# or
PYTHONPATH=. poetry run pytest
```

### Getting Help

**Check tool configuration:**
- All tool configs are in `pyproject.toml`
- Pre-commit configs are in `.pre-commit-config.yaml`

**View pre-commit hook details:**
```bash
poetry run pre-commit run --help
poetry run pre-commit run <hook-id> --help
```

**Pytest help:**
```bash
poetry run pytest --help
poetry run pytest --markers  # List all markers
```

**Debug mode:**
```bash
# Run pre-commit in verbose mode
poetry run pre-commit run --verbose --all-files

# Run pytest with full output
poetry run pytest -vv --tb=long
```

## Additional Resources

- [Poetry Documentation](https://python-poetry.org/docs/)
- [Pre-commit Documentation](https://pre-commit.com/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
