"""Wrapper around AIEnabledRE's Roslyn-based C# CallGraphAnalyzer."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


class ToolExecutionError(RuntimeError):
    """Raised when CallGraphAnalyzer fails or returns invalid output."""


def find_project_root() -> Path:
    configured_root = os.environ.get("AIENABLEDRE_ROOT")
    candidates = [Path(configured_root).expanduser()] if configured_root else []
    candidates.extend(Path(__file__).resolve().parents)
    for candidate in candidates:
        root = candidate.resolve()
        if (root / "CallGraphAnalyzer" / "CallGraphAnalyzer.csproj").is_file():
            return root
    raise ToolExecutionError(
        "AIEnabledRE root not found. Set AIENABLEDRE_ROOT to the project root."
    )


def analyze_solution_call_graph(solution_path: str, output_path: str = "") -> str:
    """Run the existing .NET analyzer and return a JSON summary."""
    root = find_project_root()
    solution = Path(solution_path).expanduser().resolve()
    if not solution.is_file():
        raise ValueError(f"Solution or project file does not exist: {solution}")
    if solution.suffix.lower() not in {".sln", ".csproj"}:
        raise ValueError("solution_path must refer to a .sln or .csproj file.")
    if shutil.which("dotnet") is None:
        raise ToolExecutionError(
            "The .NET SDK is required to run CallGraphAnalyzer but 'dotnet' was not found on PATH."
        )

    if output_path.strip():
        output = Path(output_path).expanduser()
        if not output.is_absolute():
            output = root / output
        output = output.resolve()
    else:
        output = (
            root
            / "RE-Analysis"
            / "learning-docs"
            / "call-graphs"
            / f"{solution.stem}.callgraph.json"
        )
    output.parent.mkdir(parents=True, exist_ok=True)

    project = root / "CallGraphAnalyzer" / "CallGraphAnalyzer.csproj"
    try:
        result = subprocess.run(
            ["dotnet", "run", "--project", str(project), "--", str(solution), str(output)],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=3600,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ToolExecutionError(f"Required executable not found: {exc.filename}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ToolExecutionError("Call graph analysis timed out after 3600 seconds.") from exc

    if result.returncode != 0:
        raise ToolExecutionError(
            f"CallGraphAnalyzer exited with code {result.returncode}.\n"
            f"{(result.stderr or result.stdout).strip()}"
        )
    if not output.is_file():
        raise ToolExecutionError(f"Expected call graph JSON not found: {output}")
    try:
        graph: Any = json.loads(output.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolExecutionError(f"Could not read call graph JSON {output}: {exc}") from exc
    if not isinstance(graph, dict) or not isinstance(graph.get("summary"), dict):
        raise ToolExecutionError(f"Call graph JSON is missing the summary object: {output}")

    return json.dumps(
        {
            "status": "success",
            "tool": "CallGraphAnalyzer",
            "solution_path": str(solution),
            "output_path": str(output),
            "summary": graph["summary"],
            "stdout": result.stdout.strip(),
        },
        indent=2,
    )
