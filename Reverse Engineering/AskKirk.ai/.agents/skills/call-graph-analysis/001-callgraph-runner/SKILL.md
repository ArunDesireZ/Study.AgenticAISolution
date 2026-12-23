---
name: 001-callgraph-runner
description: 'Builds and runs the CallGraphAnalyzer Roslyn tool against any .sln/.csproj (auto-discovered at the repo root or named by the user) and writes the resulting call-graph JSON into agents.callGraph.batchOutputDir. Use when the user asks to run, regenerate, or refresh the call graph.'
user-invocable: true
---

# CallGraph Runner

## When to Use
When the user asks to run `CallGraphAnalyzer`, or to generate/refresh the call graph JSON for a
solution or project.

## Prerequisites
- .NET SDK matching the analyzer's `TargetFramework` (read it from `agents.callGraph.analyzerProject`).
- Repo root is the current workspace folder (do not assume an absolute path).
- Analyzer project: `agents.callGraph.analyzerProject`.

## Resolve inputs
- `<TargetPath>`: the `.sln`, `.csproj` or batch `.json` the user named. Otherwise the single `*.sln`
  at the repo root; ask the user if there are several; fall back to a single `.csproj` if there is no `.sln`.
- `<SolutionName>`: `<TargetPath>` file name without extension.
- `<OutputPath>`: `docs\call-graphs\<SolutionName>.callgraph.json`.
- Batch mode (`.json` specs with `sln_path` entries): pass `docs\call-graphs` as the output directory;
  one `<SolutionName>.callgraph.json` is produced per solution.

## Procedure
0. **Context check.** Run `python <common.context.script> callgraph check --solution "<SolutionName>"`. If it prints
   `STATUS: UNCHANGED`, skip the build and run: report the output path and the summary it printed (from
   the callgraph context file under `common.context.root`) and stop. Any other status means continue.
1. Build the analyzer:
   ```powershell
   dotnet build .\CallGraphAnalyzer\CallGraphAnalyzer.csproj
   ```
2. Ensure the output directory exists: `docs\call-graphs` (create it if missing).
3. Run the analyzer against `<TargetPath>`, writing output directly into `agents.callGraph.batchOutputDir`:
   ```powershell
   dotnet run --project .\CallGraphAnalyzer\CallGraphAnalyzer.csproj -- "<TargetPath>" "<OutputPath>"
   ```
4. Confirm the command exits with code `0` and `<OutputPath>` was created/updated.
5. Spot-check the output JSON has non-empty `summary.projects`, `summary.methods`, and `methods` fields.
   If `summary.methods` is `0` or the run errors, report the failure — do not hand-edit the JSON.
6. **Context update.** Run `python <common.context.script> callgraph update --solution "<SolutionName>"`. It diffs methods,
   signatures and calls against the previous JSON and writes the change log and summary to
   the callgraph context file. The JSON itself is not appended to.

## Output, Rules & Known Limitations
See [references/output-and-rules.md](./references/output-and-rules.md) for the JSON output shape,
editing/failure-handling rules, and known NuGet auth limitations.
