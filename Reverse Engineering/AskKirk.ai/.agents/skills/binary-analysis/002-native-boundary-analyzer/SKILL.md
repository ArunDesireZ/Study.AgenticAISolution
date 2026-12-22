---
name: 002-native-boundary-analyzer
description: 'Step 2 of the Binary Analysis pipeline. Uses the rea MCP server to list declared P/Invoke (native) boundaries for a compiled .NET assembly and, when native evidence is supplied, verify those declarations against it. Use after artifact/member inspection and before build comparison or doc generation.'
user-invocable: false
---

# Native Boundary Analyzer

## When to Use
Second step of the REA Binary Analysis Agent pipeline — run for every inspected assembly that declares P/Invoke usage
and any DLL the user names, after `001-managed-artifact-inspector` (`agents.rea.skills.managedArtifactInspector`).
Skip for assemblies with no declared native dependencies.

## Tooling
Use the `rea` MCP server (registered in the file `agents.rea.mcpConfig`). Relevant
tools: `inspect_managed_native_boundaries`, `verify_managed_native_boundaries`.

## Procedure
1. Call `inspect_managed_native_boundaries` with `{"path": "<AbsolutePath>"}` for each in-scope assembly
   to list declared P/Invoke module/entry-point identities and any other native implementation markers
   (e.g. NativeAOT/ReadyToRun indicators). This is a static candidate list, not proof of what a call
   actually resolves to at runtime.
2. If the user supplies independent native-analysis evidence (e.g. exported symbols from a native
   binary inspected separately), call `verify_managed_native_boundaries` to compare declared module/entry-
   point identities against that evidence. Report matches, mismatches, and unresolved names — a mismatch
   is only reported when both identities are actually available.
3. If no native evidence is supplied, skip step 2 and record the declared boundaries as unverified.

## Rules
- A declared P/Invoke boundary establishes a candidate native dependency, not recovered native logic or
  confirmed runtime behavior — state this limitation whenever boundaries are reported.
- Do not attempt to decompile or trace into the native side from this skill; that is out of scope for
  the managed-code tool set (see the agent's Boundaries section).
- If a DLL reports no native boundaries, state that explicitly rather than omitting the assembly from
  the output.

## Output
`{ nativeBoundaries: [{ assembly, declared: [{ module, entryPoint }], verification: "not-performed" | { matches: [...], mismatches: [...], unresolved: [...] } }] }`
consumed by `004-binary-doc-generator` (`agents.rea.skills.binaryDocGenerator`).
