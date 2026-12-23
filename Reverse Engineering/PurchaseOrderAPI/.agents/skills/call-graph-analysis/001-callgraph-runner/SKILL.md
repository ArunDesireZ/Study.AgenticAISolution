---
name: 001-callgraph-runner
description: 'Builds and runs the CallGraphAnalyzer Roslyn tool against the NationalBuying-Svc-PurchaseOrder.sln solution and writes the resulting call-graph JSON into docs/call-graphs/. Use when the user asks to run, regenerate, or refresh the call graph for this solution.'
user-invocable: true
---

# CallGraph Runner

## When to Use
When the user asks to run `CallGraphAnalyzer`, or to generate/refresh the call graph JSON for the
`NationalBuying-Svc-PurchaseOrder` solution.

## Prerequisites
- .NET SDK 10.0 available (tool targets `net10.0`).
- Repo root is `c:\Users\2420524\OneDrive - Cognizant\PurchaseOrderAPI`.
- Analyzer project: [CallGraphAnalyzer.csproj](../../../../CallGraphAnalyzer/CallGraphAnalyzer.csproj).
- Target solution: `NationalBuying-Svc-PurchaseOrder.sln` (repo root).

## Procedure
1. Build the analyzer:
   ```powershell
   dotnet build .\CallGraphAnalyzer\CallGraphAnalyzer.csproj
   ```
2. Ensure the output directory exists: `docs\call-graphs` (create it if missing).
3. Run the analyzer against the repo solution, writing output directly into `docs/call-graphs`:
   ```powershell
   dotnet run --project .\CallGraphAnalyzer\CallGraphAnalyzer.csproj -- .\NationalBuying-Svc-PurchaseOrder.sln .\docs\call-graphs\NationalBuying-Svc-PurchaseOrder.callgraph.json
   ```
4. Confirm the command exits with code `0` and the file
   `docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json` was created/updated.
5. Spot-check the output JSON has non-empty `summary.projects`, `summary.methods`, and `methods` fields.
   If `summary.methods` is `0` or the run errors, report the failure — do not hand-edit the JSON.

## Output, Rules & Known Limitations
See [references/output-and-rules.md](./references/output-and-rules.md) for the JSON output shape,
editing/failure-handling rules, and known NuGet auth limitations.
