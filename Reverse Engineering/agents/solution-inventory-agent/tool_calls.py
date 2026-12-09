"""Wrapper around the existing AIEnabledRE solution inventory script."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any


class ToolExecutionError(RuntimeError):
    """Raised when the existing inventory tool fails or returns invalid output."""


def find_project_root() -> Path:
    configured_root = os.environ.get("AIENABLEDRE_ROOT")
    candidates = [Path(configured_root).expanduser()] if configured_root else []
    candidates.extend(Path(__file__).resolve().parents)
    for candidate in candidates:
        root = candidate.resolve()
        if (root / "RE-Analysis" / "python" / "generate_solution_project_specs.py").is_file():
            return root
    raise ToolExecutionError(
        "AIEnabledRE root not found. Set AIENABLEDRE_ROOT to the project root."
    )


def inventory_solution_projects(source_directory: str) -> str:
    """Run inventory and return a JSON result summary."""
    root = find_project_root()
    source = Path(source_directory).expanduser().resolve()
    if not source.is_dir():
        raise ValueError(f"Source directory does not exist: {source}")

    script = root / "RE-Analysis" / "python" / "generate_solution_project_specs.py"
    try:
        result = subprocess.run(
            [sys.executable, str(script), str(source)],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=3600,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ToolExecutionError(f"Python executable not found: {exc.filename}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ToolExecutionError("Inventory command timed out after 3600 seconds.") from exc

    if result.returncode != 0:
        raise ToolExecutionError(
            f"Inventory command exited with code {result.returncode}.\n"
            f"{(result.stderr or result.stdout).strip()}"
        )

    output_path = root / "RE-Analysis" / "learning-docs" / f"{source.name}_specs.json"
    if not output_path.is_file():
        raise ToolExecutionError(f"Expected inventory output not found: {output_path}")
    try:
        inventory: Any = json.loads(output_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolExecutionError(f"Could not read inventory JSON {output_path}: {exc}") from exc
    if not isinstance(inventory, list):
        raise ToolExecutionError(f"Inventory JSON must contain a top-level array: {output_path}")

    project_count = 0
    project_errors = []
    for solution in inventory:
        if not isinstance(solution, dict):
            continue
        projects = solution.get("projects", [])
        if not isinstance(projects, list):
            continue
        project_count += len(projects)
        for project in projects:
            if not isinstance(project, dict):
                continue
            specs = project.get("project-specs")
            if isinstance(specs, dict) and specs.get("error"):
                project_errors.append(
                    {
                        "solution": solution.get("solution", ""),
                        "project": project.get("project", ""),
                        "error": specs["error"],
                    }
                )

    return json.dumps(
        {
            "status": "success",
            "tool": "generate_solution_project_specs.py",
            "source_directory": str(source),
            "solutions": len(inventory),
            "projects": project_count,
            "project_parse_errors": project_errors,
            "output_path": str(output_path),
            "stdout": result.stdout.strip(),
        },
        indent=2,
    )
