---
name: 002-rubric-evaluator
description: 'Step 2 of the Scoring pipeline. For every Use Case instance located in step 1, computes Completeness, Groundedness/Accuracy, and Template Conformance per the formulas in rubric.md §3a, plus the v2.0 Business Coverage, Technical Coverage, Dependency Identification, Quality of Evidence, and Documentation Quality proxies per §3b, then averages across every UC folder into one Use Case score while keeping per-instance detail. Use after 001-artifact-locator and before the cross-document consistency check.'
user-invocable: false
---

# Rubric Evaluator

## When to Use
Second step of the Scoring Agent pipeline. Run once across every Use Case folder that
`001-artifact-locator` reported as existing; skip a UC folder only if it
has zero of its four expected files (report it as "Not Generated" instead).

## Inputs
- The instance list from 001-artifact-locator (including the `validatorReport` list and `feBlueprintPresent` map).
- `cfg.references.rubric` — formulas, weights, and the canonical template/schema reference
  per artifact type (§3a/§3b and §4).

## Procedure
For each instance:
1. **Resolve the expected structure** — open the canonical template/schema referenced in rubric.md §4 for
   this artifact type and extract its required heading list (Markdown) or key list (JSON). Do not hardcode
   this list anywhere outside rubric.md; always read it fresh so the rubric stays in sync with template edits.
2. **Template Conformance** — diff the instance's actual top-level headings (or JSON keys) against the
   expected list; compute `(matched / expected) × 100`, then subtract 10 once (not per heading) if the
   matched headings appear out of the template's order.
3. **Completeness** — for each expected heading/key, decide present/absent, then present-but-placeholder-only
   (content is just `[TODO...]`, `[NOT FOUND]`, or `Not determined from source`, worth 0.5) vs.
   present-with-real-content (worth 1). Compute `(sum of per-section credit / sections_required) × 100`.
4. **Groundedness/Accuracy** — count `[TODO:VERIFY...]`/`[TODO: verify ...]` occurrences (`todoMarkerCount`)
   and `[NOT FOUND]`/`Not determined from source` occurrences (`notFoundMarkerCount`) in the instance, then
   apply `max(0, 100 − 8×todoMarkerCount − 12×notFoundMarkerCount)`.
5. Record the three scores plus the raw counts/evidence (file:line of each marker) that produced them —
   these counts are needed verbatim for the scoring document's Findings sub-section.

After all Use Case instances are scored, average each of the three dimensions across instances to get the
Use Case artifact-type's Completeness/Groundedness/Template Conformance.

6. **Business Coverage proxy (v2.0, rubric.md §3b-5)** — for each `usecase` instance, if
   `001-artifact-locator` mapped a Validator Report to its UC folder,
   leave Business Coverage unscored here; `004-score-aggregator-doc-writer`
   computes the authoritative value from that report. Otherwise compute the fallback proxy — count
   non-placeholder `BR-n` entries under "Eligibility Rules & Business Logic" and non-placeholder rows under
   "Common Error Scenarios", divide by the expected count (every Scenario Catalog entry should have a
   corresponding `BR-n` and error-scenario row), × 100 — and tag it `(proxy, no Validator Report)`.
7. **Technical Coverage sub-check (v2.0, rubric.md §3b-6)** — for each `usecase` instance, check whether
   "API Endpoint Details" in `RE_Details.md` names a route that exists in `cfg.inputs.endpointIndexPath`
   (`cfg.inputs.endpointIndexPath`, from `agents.config.json`'s
   `agents.scoring.inputs` — never hard-code the path). Record pass/fail with evidence — this is the sole
   Technical Coverage signal in this scope; step 004 averages it across every UC instance.
8. **Dependency Identification proxy (v2.0, rubric.md §3b-7)** — same split as Business Coverage: if a
   Validator Report is mapped to the UC folder, leave it unscored here (004 computes the authoritative value
   from `results[].rule_name` prefixes `Shared package:`/`External service:`/`Data store:`/
   `Configuration setting:`). Otherwise count named dependencies (config keys, packages, external services)
   cited in `RE_Details.md` "Architecture Overview"/"Key Components"/FE-1 "Configuration", divide by an
   expected count, and tag it `(proxy, no Validator Report)`.
9. **Quality of Evidence (v2.0, rubric.md §3b-8)** — for each `usecase` instance, count rows of "Key
   Components", "Eligibility Rules & Business Logic" (`BR-n`), and "Common Error Scenarios" that carry a
   Markdown citation link (`[...](...)`) versus total rows in those sections; `(cited / total) × 100`.
10. **Documentation Quality (v2.0, rubric.md §3b-11)** — for each `usecase` instance, check the 4 sub-checks:
    Table of Contents numbered links match the actual headings 1:1; `Feature.md` has a non-empty "Glossary"
    section; internal Markdown tables have a consistent header/separator column count; every Table of
    Contents anchor link resolves to a heading that exists later in the file. Score `(checksPassed / 4) × 100`.

## Output
Per artifact type: `{ completeness, groundedness, templateConformance, businessCoverageProxy?, technicalCoverageChecks: [...], dependencyIdentificationProxy?, qualityOfEvidence, documentationQuality, instanceDetails: [{ path, completeness, groundedness, templateConformance, todoMarkerCount, notFoundMarkerCount, missingSections: [...] }] }`,
consumed by `003-cross-document-consistency-checker` and
`004-score-aggregator-doc-writer`.

## Rules
1. Use the formulas in rubric.md exactly — do not eyeball or round a dimension score without the
   underlying count/ratio backing it.
2. Every score must be traceable to a concrete heading diff or marker count; never assign a dimension
   score from a general impression of the document's quality.
3. Skip (do not score) an artifact type that 001-artifact-locator reported as `exists: false`.
4. Never compute Business Coverage or Dependency Identification from a Validator Report yourself — that is
   004's job, which has the full report content loaded; only compute the no-report fallback proxy here.

