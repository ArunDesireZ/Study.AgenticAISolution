"""Wrapper around the existing AIEnabledRE project dependency graph script."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path


class ToolExecutionError(RuntimeError):
    """Raised when the existing graph tool fails or returns invalid output."""


def find_project_root() -> Path:
    configured_root = os.environ.get("AIENABLEDRE_ROOT")
    candidates = [Path(configured_root).expanduser()] if configured_root else []
    candidates.extend(Path(__file__).resolve().parents)
    for candidate in candidates:
        root = candidate.resolve()
        if (root / "RE-Analysis" / "python" / "draw_solution_project_dependency_graph.py").is_file():
            return root
    raise ToolExecutionError(
        "AIEnabledRE root not found. Set AIENABLEDRE_ROOT to the project root."
    )


def build_project_dependency_graph(repository_name: str) -> str:
    """Generate DOT source from the matching solution/project inventory."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository_name):
        raise ValueError("repository_name must contain only letters, digits, dot, underscore, or hyphen.")

    root = find_project_root()
    learning_docs = root / "RE-Analysis" / "learning-docs"
    inventory = learning_docs / f"{repository_name}_specs.json"
    if not inventory.is_file():
        raise ValueError(
            f"Inventory not found: {inventory}. Create it with the solution inventory tool first."
        )

    script = root / "RE-Analysis" / "python" / "draw_solution_project_dependency_graph.py"
    try:
        result = subprocess.run(
            [sys.executable, str(script), repository_name],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=3600,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ToolExecutionError(f"Python executable not found: {exc.filename}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ToolExecutionError("Dependency graph command timed out after 3600 seconds.") from exc

    if result.returncode != 0:
        raise ToolExecutionError(
            f"Dependency graph command exited with code {result.returncode}.\n"
            f"{(result.stderr or result.stdout).strip()}"
        )

    output = learning_docs / f"{repository_name}_dependency_graph.dot"
    if not output.is_file():
        raise ToolExecutionError(f"Expected DOT output not found: {output}")
    try:
        dot_text = output.read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolExecutionError(f"Could not read DOT output {output}: {exc}") from exc
    if not dot_text.strip():
        raise ToolExecutionError(f"DOT output is empty: {output}")

    return json.dumps(
        {
            "status": "success",
            "tool": "draw_solution_project_dependency_graph.py",
            "repository_name": repository_name,
            "output_path": str(output),
            "format": "Graphviz DOT source (not rendered)",
            "stdout": result.stdout.strip(),
        },
        indent=2,
    )
