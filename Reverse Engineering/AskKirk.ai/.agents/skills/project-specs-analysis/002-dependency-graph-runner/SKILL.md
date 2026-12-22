---
name: 002-dependency-graph-runner
description: 'Runs the dependency graph script (agents.dependencyGraph.script) for a repo name to convert the specs JSON into a Graphviz DOT dependency graph (agents.dependencyGraph.output). Use when the user asks to run, regenerate, or refresh the solution/project dependency graph.'
user-invocable: true
---

# Dependency Graph Runner

## When to Use
When the user asks to run `draw_solution_project_dependency_graph.py`, or to generate/refresh the
solution/project dependency graph (DOT) from an existing specs JSON.

## Prerequisites
- Python 3 on `PATH` with the `graphviz` Python package (`graphviz==0.21` in
  `common.paths.pythonRequirements`). If the script fails with `ModuleNotFoundError`, report it and ask the user to install it.
  The Graphviz native `dot` executable is **not** required — the script only writes DOT source.
- Script: `agents.dependencyGraph.script`.
- Input: the file `agents.projectSpecs.output` (for the repo name), which must already exist (produced separately by
  `001-project-specs-runner` (`agents.projectSpecs.skill.file`); this skill never runs it).

## Procedure
1. Determine `{repo_name}`: by default `{{SourceName}}` — the folder name of the workspace root (the folder containing
   the file `common.paths.solutionConfig`), resolved at run time (never hard-coded); it matches the
   specs file name without `_specs.json`. Use another name only if the user gives one.
2. Ensure the file `agents.projectSpecs.output` (for the repo name) exists. If missing, report it and stop — do not
   generate it (the script would raise `FileNotFoundError`). Generate only the `.dot` output.
3. **Context check.** Run `python <common.context.script> dependency-graph check --repo-name "<repo_name>"`.
   If it prints `STATUS: UNCHANGED`, do not run the script: report the output path and the summary it printed
   (from the dependency-graph context file under `common.context.root`) and stop. Any other status means continue.
4. Run this single terminal command from the repo root (no chaining):
   ```powershell
   python <agents.dependencyGraph.script> "<repo_name>"
   ```
5. Confirm exit code `0` and the console output `Total solutions`, `Total projects`, and
   `DOT graph written to: <path>`.
6. Output is `agents.dependencyGraph.output`. Spot-check with the file-read tool (not the terminal) that the file is
   non-empty and contains a `digraph` block (first line is the comment `// Solution Project Dependency Graph`).
7. **Context update.** Run `python <common.context.script> dependency-graph update --repo-name "<repo_name>"`. It diffs
   nodes and edges against the previous graph, appends the change log to the end of the `.dot` as `//` comment lines
   (valid DOT), and rewrites the dependency-graph context file.

## Output, Rules & Known Limitations
See [references/output-and-rules.md](./references/output-and-rules.md) for the DOT conventions, rules,
and known limitations.
