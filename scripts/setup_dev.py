#!/usr/bin/env python3
"""Bootstrap local development setup for this repository.

This script:
1. Syncs the project environment via `uv sync`
2. Installs pre-commit, pre-push, and commit-msg hooks
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def run_command(command: list[str]) -> None:
    """Run a command from repository root and fail fast on errors."""
    print(f"+ {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=REPO_ROOT, check=True)


def ensure_uv_installed() -> str:
    """Return uv executable path if available, otherwise raise an error."""
    uv_path = shutil.which("uv")
    if uv_path is None:
        raise RuntimeError(
            "uv is not installed or not on PATH. Install it from "
            "https://docs.astral.sh/uv/getting-started/installation/."
        )
    return uv_path


def ensure_git_repo() -> None:
    """Ensure the script is being run from inside a Git working tree."""
    result = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or result.stdout.strip() != "true":
        raise RuntimeError(
            "This script must be run inside a Git repository working tree."
        )


def main() -> int:
    """Execute setup workflow."""
    try:
        uv = ensure_uv_installed()
        ensure_git_repo()

        print("Syncing dependencies and virtual environment...", flush=True)
        run_command([uv, "sync"])

        print("Installing git hooks (pre-commit, pre-push, commit-msg)...", flush=True)
        run_command(
            [
                uv,
                "run",
                "pre-commit",
                "install",
                "--install-hooks",
                "-t",
                "pre-commit",
                "-t",
                "pre-push",
                "-t",
                "commit-msg",
            ]
        )
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(
            "Error: command failed with exit code "
            f"{error.returncode}: {' '.join(error.cmd)}",
            file=sys.stderr,
        )
        return error.returncode

    print("Development environment setup complete.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
