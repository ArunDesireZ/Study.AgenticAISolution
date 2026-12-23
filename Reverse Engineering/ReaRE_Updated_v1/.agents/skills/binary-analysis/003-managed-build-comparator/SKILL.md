---
name: 003-managed-build-comparator
description: 'Step 3 (conditional) of the Binary Analysis pipeline. Uses the rea MCP server to diff member metadata/CIL for the same assembly across two build directories. Only runs when the user supplies a second build directory for comparison; otherwise this step is skipped entirely.'
user-invocable: false
---

# Managed Build Comparator

## When to Use
Third step of the REA Binary Analysis Agent pipeline — **only** when the user supplies a second build
directory (e.g. comparing a Release build against a previous tag, or Debug vs. Release). Skip this skill
entirely for a single-build run.

## Tooling
Use the `rea` MCP server (registered in [.vscode/mcp.json](../../../../.vscode/mcp.json)). Relevant
tool: `compare_managed_members`.

## Procedure
1. Resolve the matching assembly path in both build directories (same file name under each supplied
   root).
2. Call `compare_managed_members` with both paths, e.g.
   `{"left": {"path": "<Build1Path>"}, "right": {"path": "<Build2Path>"}}`.
3. Read the result's matched/added/removed/changed member lists. Comparison pairs members first by
   declared type + name, then by exact CIL/signature identity, then by signature, then by structural
   body shape — members whose identity could not be resolved are reported as `unknown`, not silently
   dropped.
4. Summarize for the doc generator: added types/methods, removed types/methods, methods with a changed
   `cil` or `metadata` dimension (note: an unchanged CIL digest does not guarantee unchanged literal user
   strings — the tool does not decode/compare those).
5. If build-local tokens (MVID, metadata tokens) differ between the two builds, state that tokens are
   build-local and were remapped through observed structure, not reused directly.

## Rules
- Report `unknown` members as unresolved, not as "unchanged" or "removed" — do not infer an outcome the
  tool did not state.
- A reported `changed` status for `pseudocode`/`cil` means an observed difference in raw bytes or
  decoded CIL; it does not by itself establish a behavior change.

## Output
`{ comparison: { assembly, added: [...], removed: [...], changed: [{ member, dimensions: [...] }], unknown: [...] } }`
consumed by [004-binary-doc-generator](../004-binary-doc-generator/SKILL.md).
