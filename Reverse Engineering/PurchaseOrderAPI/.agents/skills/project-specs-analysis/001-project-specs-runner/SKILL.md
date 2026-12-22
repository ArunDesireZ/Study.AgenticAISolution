---
name: 001-project-specs-runner
description: 'Runs python/generate_solution_project_specs.py against a source directory to produce the {source_name}_specs.json file (solutions, projects, project refs, NuGet packages, assembly refs) in docs/dependency-graphs/. Use when the user asks to run, regenerate, or refresh the solution/project specs JSON.'
user-invocable: true
---

# Project Specs Runner

## When to Use
When the user asks to run `generate_solution_project_specs.py`, or to generate/refresh the solution and
project specs JSON for a source directory containing one or more `.sln` files.

## Prerequisites
- Python 3 available on `PATH` (the script uses only the standard library; no `pip install` required).
- Script: [generate_solution_project_specs.py](../../../../python/generate_solution_project_specs.py).
- A source directory that contains at least one `.sln` file (searched recursively).

## Procedure
1. Resolve the source directory to an **absolute path**. A relative path is resolved by the script as
   `<repo root>\ws\<source_dir>`, which does not exist in this repo and raises `FileNotFoundError`.
   - Default, used without asking: the **current workspace root folder** (the terminal's working directory,
     where `docs\` lives), resolved at run time as `<workspace root>`. Never hard-code a path.
2. Run this single terminal command from the workspace root (no chaining or extra commands), substituting `<workspace root>`:
   ```powershell
   python .\python\generate_solution_project_specs.py "<workspace root>"
   ```
3. Confirm exit code `0` and the console output `Found N solutions.` / `Output written to: <path>`.
4. Output file is `docs/dependency-graphs/{source_name}_specs.json`, where `{source_name}` is the last
   path segment of the source directory (e.g. `...\PurchaseOrderAPI` → `PurchaseOrderAPI_specs.json`).
5. Spot-check the JSON with the file-read tool (not the terminal): it is a non-empty array, each solution has a non-empty `projects` list, and no
   project's `project-specs` contains an `error` key. Report any `error` entries — do not hand-edit.

## Output, Rules & Known Limitations
See [references/output-and-rules.md](./references/output-and-rules.md) for the exact JSON schema, path
conventions, rules, and known limitations.
