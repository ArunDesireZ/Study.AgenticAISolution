---
name: 001-managed-artifact-inspector
description: 'Step 1 of the Binary Analysis pipeline. Uses the rea MCP server (rea-agents, static .NET analysis) to identify a compiled assembly and inspect its types, members, CIL, and resources. Use as the first step when scanning compiled DLLs to (re)generate the REA assembly documents.'
user-invocable: false
---

# Managed Artifact Inspector

## When to Use
First step of the REA Binary Analysis Agent pipeline — run before native-boundary analysis, build
comparison, and before filling the per-assembly document template.

## Tooling
Use the `rea` MCP server (registered in [.vscode/mcp.json](../../../../.vscode/mcp.json), package
`rea-agents`). Relevant tools: `inspect_managed_artifact`, `inspect_managed_members`,
`inspect_analysis_view`. All are static — REA never loads or executes the inspected assembly.

## Procedure
1. Resolve the target DLL's absolute path (see the agent's **Inputs** section for the default glob and
   Debug/Release fallback).
2. Call `inspect_managed_artifact` with `{"path": "<AbsolutePath>", "detail": "summary"}` to get the
   PE/CLI classification, assembly/module identity (name, version, MVID), target framework(s), and
   metadata coverage/issues without pulling every metadata row inline.
   - If a specific row collection is needed (`references`, `resources`, `attributes`), page it via
     `inspect_analysis_view` using the returned `parent_evidence_id` and
     `view: {"kind": "managed", "collection": "<name>", "offset": 0, "limit": 16}`.
3. Call `inspect_managed_members` with `{"path": "<AbsolutePath>", "detail": "summary"}` first — whole-
   assembly `member_refs`/`exported_types` can be large even with a type filter.
   - Narrow to specific types only when needed: `{"path": "<AbsolutePath>", "type_names": ["Namespace.Type"], "detail": "summary"}`.
   - Page member collections (`types`, `exported_types`, `fields`, `methods`, `member_refs`,
     `call_edges`, `field_accesses`, `user_strings`) via `inspect_analysis_view` with
     `view: {"kind": "managed-members", "collection": "<name>", "offset": 0, "limit": 64}`.
4. For the Api assembly, identify controller types and action methods from the `types`/`methods`
   collections (names ending in `Controller`, methods with HTTP-verb-shaped names/signatures) — these
   feed the `{{CONTROLLER_ACTIONS}}` table in [004-binary-doc-generator](../004-binary-doc-generator/SKILL.md).
5. Record, per assembly: identity (name, version, MVID, target framework(s), runtime family if known),
   metadata coverage/issues, and counts of types/methods/fields reported by the summary.

## Rules
- Prefer `detail: "summary"` + paged views over unbounded `detail: "complete"` calls — complete delivery
  can return megabytes for assemblies with many member references or user strings.
- Treat every returned fact as static evidence only; never claim the assembly was executed or that a
  reconstructed method body is equivalent to original C# source.
- If metadata coverage reports `partial`/`unavailable` for a fact, write `Not determined from source` —
  never fill the gap by guessing.

## Output
`{ assemblies: [{ path, name, version, mvid, targetFrameworks, coverage, typeCount, methodCount, controllerTypes: [...], evidenceIds: {...} }] }`
consumed by [002-native-boundary-analyzer](../002-native-boundary-analyzer/SKILL.md),
[003-managed-build-comparator](../003-managed-build-comparator/SKILL.md), and
[004-binary-doc-generator](../004-binary-doc-generator/SKILL.md).
