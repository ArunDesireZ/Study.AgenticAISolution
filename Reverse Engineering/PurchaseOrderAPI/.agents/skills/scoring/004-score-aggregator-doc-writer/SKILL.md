---
name: 004-score-aggregator-doc-writer
description: 'Step 4 (final) of the Scoring pipeline. Computes Freshness via git log comparison, applies the rubric weights to produce each artifact type''s Combined Score, upserts only the relevant rows/sections of docs/scoring/{SolutionName}.scoring.md — never clobbering rows for artifact types outside the current run''s scope — then exports that file to docs/scoring/{SolutionName}.scoring.pdf in the same folder. Use after 002-rubric-evaluator and 003-cross-document-consistency-checker.'
user-invocable: false
---

# Score Aggregator & Document Writer

## When to Use
Final step of the Scoring Agent pipeline, after per-instance rubric scores (002) and cross-document
findings (003) are available for every artifact type in scope for this run.

## Inputs
- Outputs of 002-rubric-evaluator and 003-cross-document-consistency-checker.
- [ScoringDocumentTemplate.md](references/ScoringDocumentTemplate.md).
- `runCommands` access to `git log` for Freshness.

## Procedure
1. **Freshness.** For each artifact type in scope, read its own "Generated"/"Generated on" header date.
   Then run `git log -1 --format=%cI -- <path>` for each of its Freshness inputs listed in
   [rubric.md §4](references/rubric.md#4-per-artifact-type-reference). Compare the newest input date to
   the artifact's header date and apply the Freshness formula in rubric.md §3. If `git log` returns nothing
   (untracked file, shallow clone) for the artifact or any input, record Freshness as `70 (Unknown)` and say
   so — never guess a date.
2. **Combined Score.** `Combined Score = (Completeness + Groundedness + Template Conformance + Cross-Document Consistency + Freshness) / 5`,
   per rubric.md §1. Map to a status label per rubric.md §2.
3. **Read the existing document.** If `docs/scoring/{solutionName}.scoring.md` exists, read it in full. If
   not, create it from [ScoringDocumentTemplate.md](references/ScoringDocumentTemplate.md).
4. **Upsert.** Replace only:
   - the Score Summary table row(s) for the artifact type(s) in scope this run,
   - that artifact type's "## {ArtifactType}" section (Instances table + Findings),
   leaving every other artifact type's row/section byte-identical to what was already on disk.
5. **Recompute the Overall Solution Score** across all artifact types currently marked other than
   "Not Generated" in the Score Summary table (including ones untouched this run), and update the header.
6. **Append one Change Log row** — timestamp (`git log -1 --format=%cI` of HEAD, or the current date if
   unavailable), the trigger (`manual: all`, `manual: {artifactType}`, or the generator agent name that
   chained into this run, e.g. `generate-architecture-agent`), the artifact type(s) updated, and the
   resulting Overall Solution Score. Never edit or delete a prior Change Log row.
7. **Write the file**, then **export it to PDF**. Run
   `python python/convert_md_to_pdf.py docs/scoring/{solutionName}.scoring.md` via `runCommands` — it
   writes `docs/scoring/{solutionName}.scoring.pdf` next to the Markdown file (same folder, same base
   name, overwriting any prior PDF). The script needs the `markdown` and `xhtml2pdf` packages from
   `python/requirements.txt` (`pip install -r python/requirements.txt` first if the import fails). If the
   conversion still fails, report the PDF as "Not Generated (conversion failed: {reason})" in the run
   summary — never fail the whole run over the PDF step and never skip it silently.
8. Report a short chat summary: Overall Solution Score, per-artifact-type Combined Score, the top 3
   findings by estimated score impact, and the PDF output path (or the failure reason).

## Output
`docs/scoring/{solutionName}.scoring.md`, created or updated, plus
`docs/scoring/{solutionName}.scoring.pdf` exported to the same folder as the final output artifact.

## Rules
1. Never rewrite rows/sections for an artifact type that is outside this run's scope — read-modify-write,
   not regenerate-from-scratch.
2. Never fabricate a Freshness date; mark it `70 (Unknown)` with an explanation when git history isn't available.
3. An artifact type with no instance stays `Not Generated` in every column and is excluded from the
   Overall Solution Score average — it is not scored 0.
4. Findings must repeat the concrete evidence (file:line, marker counts, JSON keys) produced in steps 2–3,
   not a paraphrase.
5. The PDF export is a derived artifact, not a source of truth — always regenerate it from the just-written
   Markdown (never hand-edit or partially patch an existing PDF), and it always lives next to the .md file
   it was generated from.
