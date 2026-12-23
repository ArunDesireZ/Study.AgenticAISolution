---
name: 001-project-specs-runner
description: 'Runs the specs script (agents.projectSpecs.script) against the workspace root (resolved from the solution config file) to produce the specs JSON (agents.projectSpecs.output: solutions, projects, project refs, NuGet packages, assembly refs). Use when the user asks to run, regenerate, or refresh the solution/project specs JSON.'
user-invocable: true
---

# Project Specs Runner

## When to Use
When the user asks to run `generate_solution_project_specs.py`, or to generate/refresh the solution and
project specs JSON for a source directory containing one or more `.sln` files.

## Placeholders
Resolve at run time; never hard-code.

| Placeholder | Source |
|---|---|
| `{{SolutionName}}` | `SolutionName` in the file `common.paths.solutionConfig` |
| `{{WorkspaceRoot}}` | Absolute path of the folder containing the file `common.paths.solutionConfig` |
| `{{SourceName}}` | Last path segment of the source directory (`{{WorkspaceRoot}}` by default); names the output file |

## Prerequisites
- Python 3 available on `PATH` (the script uses only the standard library; no `pip install` required).
- Script: `agents.projectSpecs.script`.
- The file `common.paths.solutionConfig` with a non-empty `SolutionName`.
- A source directory that contains at least one `.sln` file (searched recursively).

## Procedure
1. Read the file `common.paths.solutionConfig` and resolve `{{SolutionName}}`, `{{WorkspaceRoot}}` and `{{SourceName}}`.
   If the file or `SolutionName` is missing, report it and stop.
2. Resolve the source directory to an **absolute path**. A relative path is resolved by the script as
   `<repo root>\ws\<source_dir>`, which does not exist in this repo and raises `FileNotFoundError`.
   - Default, used without asking: `{{WorkspaceRoot}}`.
3. **Context check.** From `{{WorkspaceRoot}}` run `python <common.context.script> project-specs check`.
   If it prints `STATUS: UNCHANGED`, do not run the script: report the output path and the summary it printed
   (from the project-specs context file under `common.context.root`) and stop. Any other status means continue.
4. Run this single terminal command from `{{WorkspaceRoot}}` (no chaining):
   ```powershell
   python <agents.projectSpecs.script> "{{WorkspaceRoot}}"
   ```
5. Confirm exit code `0` and the console output `Found N solutions.` / `Output written to: <path>`.
6. Output file is `agents.projectSpecs.output` (the name comes from the source directory,
   not from `{{SolutionName}}`, because the script is not modified).
7. Spot-check the JSON with the file-read tool (not the terminal): it is a non-empty array, each solution has a non-empty `projects` list, and no
   project's `project-specs` contains an `error` key. Report any `error` entries — do not hand-edit.
8. **Context update.** Run `python <common.context.script> project-specs update`. It diffs the new JSON against the
   previous one (projects, target frameworks, project refs, packages, assembly refs) and writes the change log and
   summary to the project-specs context file. The JSON itself is never appended to (other scripts parse it).

## Output, Rules & Known Limitations
See [references/output-and-rules.md](./references/output-and-rules.md) for the exact JSON schema, path
conventions, rules, and known limitations.
