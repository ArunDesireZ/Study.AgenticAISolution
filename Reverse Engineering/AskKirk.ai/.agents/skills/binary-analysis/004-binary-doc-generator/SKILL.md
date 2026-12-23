---
name: 004-binary-doc-generator
description: 'Step 4 (final) of the Binary Analysis pipeline. Fills the REA assembly and summary templates and writes the per-assembly and summary documents named by agents.rea.output.assembly and agents.rea.output.summary. Use as the final step after 001-003 have produced their outputs.'
user-invocable: false
---

# Binary Doc Generator

## When to Use
Final step of the REA Binary Analysis Agent pipeline, once artifact/member inspection
(`agents.rea.skills.managedArtifactInspector`), native-boundary analysis
(`agents.rea.skills.nativeBoundaryAnalyzer`), and — when applicable — build comparison
(`agents.rea.skills.managedBuildComparator`) have produced their outputs.

## Inputs
- Templates: `agents.rea.templates.assembly`,
  `agents.rea.templates.summary`
- Per-assembly identity/members from `001-managed-artifact-inspector` (`agents.rea.skills.managedArtifactInspector`)
- Native boundaries from `002-native-boundary-analyzer` (`agents.rea.skills.nativeBoundaryAnalyzer`)
- Build comparison (if run) from `003-managed-build-comparator` (`agents.rea.skills.managedBuildComparator`)

## Placeholder Map — `REA-Assembly-Document.md` (one per assembly)
| Placeholder | Source |
|---|---|
| `{{ASSEMBLY_NAME}}` | Assembly simple name from `inspect_managed_artifact` |
| `{{ASSEMBLY_PATH}}` | Resolved absolute/relative DLL path analyzed |
| `{{ASSEMBLY_VERSION}}` / `{{MVID}}` / `{{TARGET_FRAMEWORKS}}` | From `inspect_managed_artifact` |
| `{{GENERATED_ON}}` | Current timestamp (`yyyy-MM-dd HH:mm`) |
| `{{METADATA_COVERAGE}}` | Coverage/issues reported by `inspect_managed_artifact`/`inspect_managed_members` |
| `{{TYPE_MEMBER_SUMMARY}}` | Counts and notable types/methods from step 001 |
| `{{CONTROLLER_ACTIONS}}` | Controller/action table (only for Api-layer assemblies) |
| `{{NATIVE_BOUNDARIES}}` | Declared P/Invoke boundaries and verification status from step 002 |
| `{{BUILD_COMPARISON}}` | Added/removed/changed members from step 003, or `Not run — no second build supplied` |
| `{{LIMITATIONS}}` | Every "Not determined from source" / unresolved / unknown fact called out by REA |

## Placeholder Map — `REA-Summary-Document.md`
| Placeholder | Source |
|---|---|
| `{{SOLUTION_NAME}}` | `SolutionName` in the file `common.paths.solutionConfig` |
| `{{GENERATED_ON}}` | Current timestamp (`yyyy-MM-dd HH:mm`) |
| `{{ASSEMBLIES_TABLE}}` | One row per inspected assembly: name, version, target framework(s), link to its file (`agents.rea.output.assembly`) |
| `{{NATIVE_BOUNDARY_OVERVIEW}}` | Cross-assembly rollup of declared native dependencies |

## Procedure
1. Read both templates under `./assets/`.
2. For each inspected assembly, render `REA-Assembly-Document.md` with its placeholders filled and write
   it to `agents.rea.output.assembly`.
3. Render `REA-Summary-Document.md` once, aggregating across all inspected assemblies, and write it to
   `agents.rea.output.summary`.
4. Substitute every placeholder; write `Not determined from source` where REA did not return a fact, and
   never fill a gap by inventing a type, method, or route.
5. Quote REA's own limitation text (e.g. "this is a candidate native boundary, not recovered native
   semantics") next to the finding it qualifies rather than paraphrasing it away.
