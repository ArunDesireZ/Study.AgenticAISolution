# Output, Rules, and Known Limitations

## Output
- `docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json` — see
  [README.md](../../../../../CallGraphAnalyzer/README.md) for the full JSON shape
  (`summary`, `methods`, `external_calls`).

## Rules
- Never hand-edit the generated JSON; always regenerate via the tool.
- If the build fails, report the compiler error and stop — do not attempt to fix unrelated source code.
- Exit code `1` means invalid usage (missing/bad arguments); exit code `2` means batch mode had partial
  failures. A single-solution run should only return `0` or raise an exception.
