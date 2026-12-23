---
name: 002-dependency-graph-runner
description: 'Runs python/draw_solution_project_dependency_graph.py for a repo name to convert {repo_name}_specs.json into a Graphviz DOT dependency graph ({repo_name}_dependency_graph.dot) in docs/dependency-graphs/. Use when the user asks to run, regenerate, or refresh the solution/project dependency graph.'
user-invocable: true
---

# Dependency Graph Runner

## When to Use
When the user asks to run `draw_solution_project_dependency_graph.py`, or to generate/refresh the
solution/project dependency graph (DOT) from an existing specs JSON.

## Prerequisites
- Python 3 on `PATH` with the `graphviz` Python package (`graphviz==0.21` in
  `python/requirements.txt`). If the script fails with `ModuleNotFoundError`, report it and ask the user to install it.
  The Graphviz native `dot` executable is **not** required — the script only writes DOT source.
- Script: [draw_solution_project_dependency_graph.py](../../../../python/draw_solution_project_dependency_graph.py).
- Input: `docs/dependency-graphs/{repo_name}_specs.json`, which must already exist (produced separately by
  [001-project-specs-runner](../001-project-specs-runner/SKILL.md); this skill never runs it).

## Procedure
1. Determine `{repo_name}`: by default the folder name of the current workspace root, resolved at run time
   (never hard-coded); it matches the specs file name without `_specs.json`. Use another name only if the user gives one
   (e.g. `ecomm-webapi`, `ecomm-nc-oms`).
2. Ensure `docs/dependency-graphs/{repo_name}_specs.json` exists. If missing, report it and stop — do not
   generate it (the script would raise `FileNotFoundError`). Generate only the `.dot` output.
3. Run this single terminal command from the repo root (no chaining or extra commands):
   ```powershell
   python .\python\draw_solution_project_dependency_graph.py "<repo_name>"
   ```
4. Confirm exit code `0` and the console output `Total solutions`, `Total projects`, and
   `DOT graph written to: <path>`.
5. Output is `docs/dependency-graphs/{repo_name}_dependency_graph.dot`. Spot-check with the file-read tool (not the terminal) that the file is
   non-empty and contains a `digraph` block (first line is the comment `// Solution Project Dependency Graph`).

## Output, Rules & Known Limitations
See [references/output-and-rules.md](./references/output-and-rules.md) for the DOT conventions, rules,
and known limitations.
