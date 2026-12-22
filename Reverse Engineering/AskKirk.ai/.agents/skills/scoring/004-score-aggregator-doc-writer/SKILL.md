---
name: 004-score-aggregator-doc-writer
description: 'Step 4 (final) of the Scoring pipeline. Computes Freshness and the Use Case Combined Score, ingests every Validator Report to compute Business Coverage/Dependency Identification/Traceability/a scaled-and-capped Validator Impact penalty (no finding is penalized in more than one place), computes Testability from Scenario Catalog breadth and Documentation Quality from RE document evidence (neither depends on the Forward Engineering Blueprint, which this repo never generates), applies the v2.0 weighted formula and Decision Rules to produce overallScore/readinessLevel/status/confidenceLevel/goNoGoDecision, upserts the scoring Markdown (agents.scoring.output.markdown) (Use Case section + Enterprise Readiness Assessment section), writes the scoring JSON (agents.scoring.output.json), and exports the PDF (agents.scoring.output.pdf). Use after 002-rubric-evaluator and 003-cross-document-consistency-checker.'
user-invocable: false
---

# Score Aggregator & Document Writer

## When to Use
Final step of the Scoring Agent pipeline, after per-instance rubric scores (002) and cross-document
findings (003) are available for every Use Case folder in scope for this run.

## Inputs
- Outputs of 002-rubric-evaluator and 003-cross-document-consistency-checker (`crossDocConsistency` + internal `findings` only — 003 never reads a Validator Report).
- Every Validator Report JSON located by 001-artifact-locator (`cfg.inputs.validatorReportGlobs`:
  `cfg.inputs.validatorReportGlobs`) — read in full here, not just the summary
  001 recorded.
- [rubric.md](references/rubric.md) — §1a/§3a (legacy), §1b/§2b/§3b/§6/§7/§8/§9 (v2.0).
- [ScoringDocumentTemplate.md](references/ScoringDocumentTemplate.md).
- `runCommands` access to `git log` for Freshness and `cfg.script.pdfExport` (from
  `cfg.script.scriptWorkingDirectory`) for the PDF export. `cfg.*` means `agents.scoring.*` in
  `agents.config.json` — read it fresh every run, never hard-code these paths.

## Procedure

### Part A — Use Case Combined Score
1. **Freshness.** Read the "Generated"/"Generated on" header date of each UC's `RE_Details.md`. Then run
   `git log -1 --format=%cI -- <path>` for each of its Freshness inputs listed in
   [rubric.md §4](references/rubric.md#4-per-artifact-type-reference). Compare the newest input date to
   the artifact's header date and apply the Freshness formula in rubric.md §3a. If `git log` returns nothing
   (untracked file, shallow clone) for the artifact or any input, record Freshness as `70 (Unknown)` and say
   so — never guess a date.
2. **Combined Score.** `Combined Score = (Completeness + Groundedness + Template Conformance + Cross-Document Consistency + Freshness) / 5`,
   per rubric.md §1a, averaged across every UC instance. Map to a status label per rubric.md §2a.

### Part B — v2.0 enterprise dimensions and Validator ingestion
3. **Ingest every Validator Report.** For each report, read `results[]`, `unmapped_requirements[]`,
   `use_case_gaps[]`, `summary`, and `generated_on` in full. **First remove every cross-cutting platform rule**
   (rubric.md §6a — authentication pipeline, rate limiting, required headers, CORS, security headers, Swagger)
   from `results[]` and recompute the report's in-scope counts (`applicableRules_inScope`, in-scope status
   counts); every later step in Part B uses only the in-scope entries and counts, never `summary` as written.
   Keep the list of excluded rules (`rule_id`, `rule_name`, `status`, `severity`) for step 16. Then apply the
   deterministic mapping in rubric.md §6
   to classify every finding (Critical/Major/Missing Business Rule/Missing Mandatory Section/Hallucination
   are the only categories still penalized; everything else — Partially Covered, Missing non-High,
   Conflicting on a non-security rule, Traceability Gaps, `use_case_gaps[]` — lowers its one §3b dimension
   only, per the "counted once" rule), citing the `finding_id`/evidence that justifies each classification.
   Compute `evidenceCoveragePct` per report (rubric.md §7 rule 3), then average across reports in scope.
4. **Business Coverage (rubric.md §3b-5).** For each UC with a mapped Validator Report, compute
   `(coveredRuleCount + 0.5 × partiallyCoveredRuleCount) / applicableRuleCount × 100`, where
   `applicableRuleCount = applicableRules_inScope − count(status == "To Confirm")` (in-scope, rubric.md §6a). List each excluded
   `"To Confirm"` rule under `recommendations`, never as a penalty. For a UC with no report, use 002's
   fallback proxy and keep the `(proxy, no Validator Report)` tag. Average across all UCs in scope.
5. **Technical Coverage (rubric.md §3b-6).** Take 002's single "APIs identified" sub-check result directly —
   there is only one sub-check in this scope, so no averaging against Components/Integrations/Database is
   needed.
6. **Dependency Identification (rubric.md §3b-7).** For each UC with a mapped Validator Report, compute
   `(coveredDependencyRuleCount + 0.5 × partiallyCoveredDependencyRuleCount) / applicableDependencyRuleCount × 100`
   over every `results[]` entry whose `rule_name` is prefixed `Shared package:`/`External service:`/
   `Data store:`/`Configuration setting:` that is still in scope after the rubric.md §6a exclusion. For a UC with no report, fall back to the named-dependency proxy
   from `RE_Details.md` "Architecture Overview"/"Key Components"/FE-1 "Configuration", tagged
   `(proxy, no Validator Report)`. Average across all UCs in scope.
7. **Traceability (rubric.md §3b-4).** Compute the 4 link coverages (Business Rule→Use Case, Use Case→Story,
   Story→API, API→Database) from the `RE_Details.md`/`Feature.md`/`endpoint-index.json` evidence, keeping
   each link's numerator/denominator. Average for the dimension score; also feed
   `traceabilityCoveragePct` into Decision Rule 4.
8. **Consistency (rubric.md §3b-3).** Combine 003's `crossDocConsistency` output (internal self-consistency
   only) with two checks this step computes directly against the Use Case docs it already has loaded —
   every Validator Report `results[]` entry with `status: "Conflicting"` and every `use_case_gaps[]` entry
   (each is one additional inconsistency) — into the final ratio. This Validator-vs-Use-Case comparison
   never goes through 003; 003 only ever compares a UC folder's own four files against each other. Neither
   is penalized again in step 13.
9. **Testability (rubric.md §3b-9).** Per UC folder, check Scenario Catalog breadth only. Average across UCs.
    This agent never checks, greps, or scores a project's actual unit test coverage — `UnitTests/**/*.cs` (or
    any test project) is out of scope for Testability. It also never requires or compares against the
    Forward Engineering Blueprint (FE-1..FE-8) for this dimension — a UC folder with no FE Blueprint is not
    penalized under Testability (the Blueprint's absence is already reflected, once, in Completeness §3b-1).
10. **Documentation Quality (rubric.md §3b-10).** Per UC folder, check the 4 sub-checks: Table of Contents
    accuracy, non-empty `Feature.md` "Glossary" section, well-formed Markdown tables (consistent column
    count), and resolvable Table of Contents anchor links. Average across UCs.
11. **Completeness (v2.0, rubric.md §3b-1), Accuracy (v2.0, rubric.md §3b-2), and Quality of Evidence
    (v2.0, rubric.md §3b-8).** Roll up 002's per-instance Completeness/Groundedness/citation-density scores
    across every RE/FE instance in scope, and apply the artifact-category presence term (rubric.md §8) for
    Completeness. Accuracy is the plain average of 002's per-instance Groundedness scores — no Validator
    `"Conflicting"` subtraction here; that signal now lives only in Consistency (step 8) and, if
    security-relevant, the Critical Finding penalty (step 12).
12. **Scaled penalty, weighted score, and overallScore (rubric.md §6, §1b).**
    - `rawPenalty = Σ(penalty × count)` over Critical Finding (−5), Major Finding (−2, `"Missing"` +
      `severity: "High"` only), Missing Business Rule (−1), Missing Mandatory Section (−3) — do not include
      Hallucination, Minor Findings, non-security Conflicting, or Traceability Gaps (those dimensions already
      reflect them; see rubric.md §6's "counted once" table).
    - `applicableRules = Σ applicableRules_inScope` across every Validator Report in scope (rubric.md §6a).
      Findings on cross-cutting rules are never Critical/Major/Minor — they were removed in step 3.
    - `penaltyApplied = min(15, (applicableRules > 0 ? rawPenalty / applicableRules : 0) × 25) + 10 × hallucinationFindingCount`.
      If `applicableRules == 0`, set `penaltyApplied = 0` and `confidenceLevel = "LOW"`, and say so.
    - `weightedScore = Σ(dimensionScore_i × weight_i)` per rubric.md §1b.
    - `overallScore = round(clamp(weightedScore − penaltyApplied − traceabilityReduction(§7), 0, 100))`.
13. **Readiness, status, confidence, decision.** Classify `readinessLevel` per rubric.md §2b, then apply the
    Decision Rules in rubric.md §7 in order (FAIL threshold, Hallucination cap, Evidence Coverage confidence,
    Traceability reduction, final `goNoGoDecision`).
14. **Build the v2.0 JSON** exactly per rubric.md §9 — `strengths`/`weaknesses` from dimensions scoring
    ≥85/≤60, `criticalRisks` from every Critical/Hallucination Finding, `recommendations` mapped 1:1 to a
    weakness/risk, all with concrete citations (`modernizationAssessment` is no longer emitted — the
    dimension is retired, see rubric.md §1b).

### Part C — write outputs
15. **Read the existing document.** If `cfg.output.markdown`
   exists, read it in full. If not, create it from [ScoringDocumentTemplate.md](references/ScoringDocumentTemplate.md),
   after ensuring `cfg.output.createDirs` exist.
16. **Upsert.** Replace only:
   - the Score Summary table's single Use Case row,
   - the "## Use Case" section (Instances table + Findings),
   - the entire "## Enterprise Readiness Assessment (v2.0)" section (always fully regenerated this run —
     it is solution-wide), including a "Cross-cutting rules excluded (rubric.md §6a)" table under Validator
     Impact listing, per report, each excluded rule's `rule_id`/`rule_name`/Validator `status`/`severity`,

   leaving the header's timestamp/score fields current but the rest of the document byte-identical to what
   was already on disk.
17. **Recompute the Overall Solution Score** from the single Use Case Combined Score, and update the header.
18. **Append one Change Log row** — timestamp (`git log -1 --format=%cI` of HEAD, or the current date if
   unavailable), the trigger (`manual: score-outputs`, or the generator agent name that chained into this
   run — `usecase-generator-agent` or `validator-agent`), the Use Case Combined Score, and the v2.0
   `overallScore`/`readinessLevel`. Never edit or delete a prior Change Log row.
19. **Write `cfg.output.json`** — the step-14 JSON object,
   overwritten in full each run (it has no upsert concept; it is always the latest solution-wide snapshot).
20. **Write the Markdown file**, then **export it to PDF**. Run
   `python {cfg.script.pdfExport} {cfg.output.markdown}` (from `cfg.script.scriptWorkingDirectory`, i.e.
   `python <cfg.script.pdfExport> <cfg.output.markdown>`) via `runCommands` — it
   writes `cfg.output.pdf` next to the Markdown file (same
   folder, same base name, overwriting any prior PDF). The script needs the `markdown` and `xhtml2pdf`
   packages from `{cfg.script.scriptWorkingDirectory}/requirements.txt` (`pip install -r
   `common.paths.pythonRequirements` first if the import fails). If the conversion still fails, report the PDF as
   "Not Generated (conversion failed: {reason})" in the run summary — never fail the whole run over the PDF
   step and never skip it silently.
21. **Context update.** Run `python <common.context.script> scoring update`. It diffs the Markdown by section and the JSON by
   field against the previous run and rewrites the scoring context file. The change log is never appended to the Markdown,
   JSON or PDF. Do not edit the context file by hand.
22. Report a short chat summary: legacy Overall Solution Score, v2.0 `overallScore`/`readinessLevel`/
   `status`/`goNoGoDecision`, the top 3 findings by estimated score impact, and the `.md`/`.json`/`.pdf`
   output paths (or the failure reason for any that failed).

## Output
`cfg.output.markdown` (created or updated), `cfg.output.json`
(full v2.0 object per rubric.md §9, rewritten each run), and `cfg.output.pdf`
exported from the just-written Markdown.

## Rules
1. Never rewrite the document from scratch — read-modify-write the Use Case row/section only, except the
   Enterprise Readiness Assessment section, which is always solution-wide and always regenerated in full.
2. Never fabricate a Freshness date; mark it `70 (Unknown)` with an explanation when git history isn't available.
3. A UC folder with no instance (or a Validator Report that doesn't exist) stays `Not Generated`/`Not
   Validated` — it is not scored 0. A missing RE/FE category still counts against the v2.0
   Completeness/Modernization Readiness dimensions per rubric.md §3b where documented.
4. Findings must repeat the concrete evidence (file:line, marker counts, JSON keys, Validator `finding_id`),
   not a paraphrase.
5. Never classify a Validator Report finding outside the deterministic mapping in rubric.md §6 — if a finding
   doesn't clearly fit a row, use the catch-all Minor Finding row and say so, don't invent a new category.
6. `cfg.output.json` is always a full rewrite of the latest snapshot — unlike the
   Markdown file, it has no upsert/partial-update concept.
7. The PDF export is a derived artifact, not a source of truth — always regenerate it from the just-written
   Markdown (never hand-edit or partially patch an existing PDF), and it always lives next to the .md file
   it was generated from.

