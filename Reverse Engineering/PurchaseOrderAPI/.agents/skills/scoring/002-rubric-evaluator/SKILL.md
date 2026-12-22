---
name: 002-rubric-evaluator
description: 'Step 2 of the Scoring pipeline. For every artifact instance located in step 1, computes Completeness, Groundedness/Accuracy, and Template Conformance per the formulas in rubric.md, then averages multi-instance artifact types (README, Use Case) into one artifact-type score while keeping per-instance detail. Use after 001-artifact-locator and before the cross-document consistency check.'
user-invocable: false
---

# Rubric Evaluator

## When to Use
Second step of the Scoring Agent pipeline. Run once per artifact type that [001-artifact-locator](../001-artifact-locator/SKILL.md)
reported as existing; skip artifact types marked "Not Generated".

## Inputs
- The instance list from 001-artifact-locator.
- [rubric.md](../004-score-aggregator-doc-writer/references/rubric.md) — formulas, weights, and the canonical template/schema reference
  per artifact type (§3 and §4).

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

After all instances of a multi-instance type (`readme`, `usecase`) are scored, average each of the three
dimensions across instances to get that artifact-type's Completeness/Groundedness/Template Conformance.
Single-instance types (`architecture`, `database`, `callgraph`) use their one instance's scores directly.

## Output
Per artifact type: `{ completeness, groundedness, templateConformance, instanceDetails: [{ path, completeness, groundedness, templateConformance, todoMarkerCount, notFoundMarkerCount, missingSections: [...] }] }`,
consumed by [003-cross-document-consistency-checker](../003-cross-document-consistency-checker/SKILL.md) and
[004-score-aggregator-doc-writer](../004-score-aggregator-doc-writer/SKILL.md).

## Rules
1. Use the formulas in rubric.md exactly — do not eyeball or round a dimension score without the
   underlying count/ratio backing it.
2. Every score must be traceable to a concrete heading diff or marker count; never assign a dimension
   score from a general impression of the document's quality.
3. Skip (do not score) an artifact type that 001-artifact-locator reported as `exists: false`.
