---
name: 001-artifact-locator
description: 'Step 1 of the Scoring pipeline. Resolves which Use Case folders exist on disk for the solution, lists every instance (one per UC), locates every Validator Report (mandatory input), and flags a missing Use Case folder or Validator Report as "Not Generated"/"Not Validated" instead of letting later steps fabricate a score. Use as the first step whenever the scoring-agent runs.'
user-invocable: false
---

# Artifact Locator

## When to Use
Always the first step of the Scoring Agent pipeline — run before any rubric scoring or cross-document
checks. Re-run it whenever `solutionName` changes or the use case folder is regenerated.

## Inputs
- `solutionName`: never hard-coded — read `SolutionName` from the file `common.paths.solutionConfig`
  (repo root) unless the caller names a different one. Stop and ask if the file or key is missing.
- Every glob/path this step resolves (`useCaseGlob`, `useCaseFiles`, `validatorReportGlobs`,
  `endpointIndexPath`) comes from `agents.config.json`'s `agents.scoring.inputs`
  — never hard-code a path here; read it fresh every run. In the rest of this file, `cfg.<key>` means
  `agents.scoring.<key>`.

## Procedure
0. **Context check.** Run `python <common.context.script> scoring check`. If it prints `STATUS: UNCHANGED`, stop the whole
   pipeline: do not run steps 002-004 or the PDF export, and report the existing outputs and the score summary the check
   printed (see "Context Memory" in the scoring agent file (`agents.scoring.agent.file`)). An explicit user
   request to re-score overrides this.
1. Resolve the Use Case instances using `cfg.inputs.useCaseGlob` and the path pattern in
   `cfg.references.rubric` §4:
   each resolved folder is expected to hold the files in `cfg.inputs.useCaseFiles` (`Feature.md`,
   `RE_Details.md`, `Sequence_Diagrams.md`, `BusinessLogic.txt`; multi-instance, one per use case). Each
   `RE_Details.md` is also the `feBlueprint` instance for its UC — do not locate it separately, just note
   whether its `## Forward Engineering Blueprint` subsection (`FE-1`…`FE-8`) is present.
2. For each resolved folder, record whether its expected files (`cfg.inputs.useCaseFiles`) actually exist.
   Do not open or summarize content yet — that is step 002/003's job.
3. **Mandatory, every run:** glob every pattern in `cfg.inputs.validatorReportGlobs`
   (`cfg.inputs.validatorReportGlobs`). For
   each, read only its `endpoints[].endpoint` and `generated_on` fields (full content parsing is step
   002/004's job) and record which Golden Set endpoint/UC folder it maps to via `cfg.inputs.endpointIndexPath`
   (`cfg.inputs.endpointIndexPath`). If zero reports exist, record `validatorReports: []` and flag it
   — every later step must treat Business Coverage, Traceability, and Validator Impact as unavailable, not
   zero.
4. If a UC folder is missing one of its required files (e.g. a UC folder without `BusinessLogic.txt`),
   still list the instance but flag the missing file by name — this feeds the Completeness score in 002,
   it is not a locator failure.

## Output
A list consumed by `002-rubric-evaluator`,
`003-cross-document-consistency-checker`, and
`004-score-aggregator-doc-writer`:

```
[
  { "artifactType": "usecase", "instances": ["<use case folder>/UC-001-.../", "..."], "exists": true,
    "feBlueprintPresent": { "<use case folder>/UC-001-.../": true, "...": true } },
  { "artifactType": "validatorReport", "instances": ["<validator reports folder>/{id}_Validation_Report.json", "..."],
    "exists": true, "endpointMap": { "<validator reports folder>/{id}_Validation_Report.json": "<use case folder>/UC-001-.../" } }
]
```

## Rules
1. Never invent a file's existence or content — only report what was actually found on disk.
2. A zero-instance glob is `exists: false` and must be reported downstream as "Not Generated", not scored 0.
3. `validatorReport` is a **mandatory** input for the v2.0 dimensions (Business Coverage, Traceability,
   Validator Impact) in `004-score-aggregator-doc-writer` — if
   `exists: false`, every downstream step must say "Not Validated" / lower `confidenceLevel`, never fabricate
   a Validator finding.
4. Do not write anything in this step — it is read-only discovery.

