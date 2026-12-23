---
name: 001-artifact-locator
description: 'Step 1 of the Scoring pipeline. Resolves which artifact files exist on disk for a requested artifact type (or all types) and solution, lists every instance for multi-instance types (README, Use Case), and flags missing artifacts as "Not Generated" instead of letting later steps fabricate a score. Use as the first step whenever the scoring-agent runs.'
user-invocable: false
---

# Artifact Locator

## When to Use
Always the first step of the Scoring Agent pipeline — run before any rubric scoring or cross-document
checks. Re-run it whenever the requested `artifactType` or `solutionName` changes.

## Inputs
- `artifactType`: one of `architecture | readme | database | callgraph | usecase | all`.
- `solutionName`: defaults to the repo's `.sln` base name (`NationalBuying-Svc-PurchaseOrder`) unless the
  caller names a different one.

## Procedure
1. Resolve canonical path(s) for the requested type(s) using the path patterns in
   [rubric.md §4](../004-score-aggregator-doc-writer/references/rubric.md#4-per-artifact-type-reference):
   - `architecture` → `docs/architecture/{solutionName}.architecture.md` (single instance).
   - `database` → `docs/{DatabaseName}-Database-Document.md` (single instance; `{DatabaseName}` comes from
     `.vscode/database.env`'s `DB_DATABASE`, or glob `docs/*-Database-Document.md` if that file is absent).
   - `callgraph` → `docs/call-graphs/{solutionName}.callgraph.json` (single instance).
   - `readme` → glob `docs/readme/{solutionName}/*.README.md` (multi-instance, one per project).
   - `usecase` → glob `usecases/UC-*/` folders, each expected to hold `Feature.md`, `RE_Details.md`,
     `Sequence_Diagrams.md`, `BusinessLogic.txt` (multi-instance, one per use case).
   - `all` → resolve every type above.
2. For each resolved path/glob, record whether the file(s) actually exist. Do not open or summarize
   content yet — that is step 002/003's job.
3. Additionally check for the known legacy duplicate `docs/PurchaseOrder-Architecture.md` whenever
   `artifactType` includes `architecture`. If present, record it separately as `legacyDuplicate` — it is
   never the scored instance.
4. For `usecase`/`readme`, if a folder/instance is missing one of its required files (e.g. a UC folder
   without `BusinessLogic.txt`), still list the instance but flag the missing file by name — this feeds
   the Completeness score in 002, it is not a locator failure.

## Output
A list consumed by [002-rubric-evaluator](../002-rubric-evaluator/SKILL.md),
[003-cross-document-consistency-checker](../003-cross-document-consistency-checker/SKILL.md), and
[004-score-aggregator-doc-writer](../004-score-aggregator-doc-writer/SKILL.md):

```
[
  { "artifactType": "architecture", "instances": ["docs/architecture/{solutionName}.architecture.md"],
    "exists": true, "legacyDuplicate": "docs/PurchaseOrder-Architecture.md" | null },
  { "artifactType": "database", "instances": ["docs/{DatabaseName}-Database-Document.md"], "exists": true },
  { "artifactType": "callgraph", "instances": ["docs/call-graphs/{solutionName}.callgraph.json"], "exists": true },
  { "artifactType": "readme", "instances": [], "exists": false },
  { "artifactType": "usecase", "instances": ["usecases/UC-001-.../", "..."], "exists": true }
]
```

## Rules
1. Never invent a file's existence or content — only report what was actually found on disk.
2. An artifact type with zero instances is `exists: false` and must be reported downstream as
   "Not Generated", not scored 0.
3. Report the legacy duplicate's existence; never treat it as the canonical architecture instance.
4. Do not write anything in this step — it is read-only discovery.
