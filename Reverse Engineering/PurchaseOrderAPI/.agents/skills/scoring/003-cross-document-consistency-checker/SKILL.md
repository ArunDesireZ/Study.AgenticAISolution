---
name: 003-cross-document-consistency-checker
description: 'Step 3 of the Scoring pipeline. Cross-checks facts (project names, table/column names, API routes, method names) between sibling artifacts (architecture, database, use case, README, call graph), and applies an internal self-consistency check instead for the two leaf/source-of-truth artifacts (Database doc, Call Graph JSON). Use after 002-rubric-evaluator and before writing the scoring document.'
user-invocable: false
---

# Cross-Document Consistency Checker

## When to Use
Third step of the Scoring Agent pipeline. Needs every present sibling artifact loaded together, so run it
once per scoring run (not per artifact type) after [002-rubric-evaluator](../002-rubric-evaluator/SKILL.md).

## Inputs
- The full instance list from [001-artifact-locator](../001-artifact-locator/SKILL.md) (to know which
  sibling artifacts actually exist and can be compared against).
- rubric.md §3 (Cross-Document Consistency formula) and §4 (per-type reference).

## Procedure
Run only the checks whose both sides exist; skip (do not penalize) a check whose comparison target is
"Not Generated".

1. **Architecture ↔ specs/dependency-graph** — every project named in the architecture doc's Component
   Breakdown must match a `projectid` in `docs/dependency-graphs/{Solution}_specs.json` /
   `_dependency_graph.dot`.
2. **Use Case ↔ Database doc** — every table/column name cited in a `RE_Details.md`'s "Database Schema &
   Tables" section must exist as a table/column in the Database doc.
3. **Use Case ↔ README ↔ Architecture** — every API route/endpoint cited in a `RE_Details.md`'s "API
   Endpoint Details" section should appear consistently (same route, same HTTP method) in the matching
   README's "Entry Points" section and the architecture doc's Component Breakdown, when those sections cite
   routes at all.
4. **Use Case ↔ Call Graph** — every `file:line`-cited method in a `RE_Details.md`'s "Code Call Flows"
   section should correspond to a key (or a `File`/`Line` match) in `callgraph.json`'s `methods` map.
5. **Database doc self-consistency (leaf artifact)** — every foreign-key target table referenced in a
   table's definition must itself appear as a documented table in the same Database doc.
6. **Call Graph JSON self-consistency (leaf artifact)** — `summary.methods` must equal the number of keys in
   `methods`; `summary.internal_edges` must equal the total count of `Calls` entries across all methods;
   `summary.external_calls` must equal the total count of `ExternalCalls` entries across all methods.

For each check, record `consistent` or `inconsistent` with the exact evidence (`file:line` on both sides,
or the JSON key/count that disagrees). Compute per artifact type:
`Cross-Document Consistency = (consistent_facts_checked / total_facts_checked) × 100`.

## Output
Per artifact type: `{ crossDocConsistency, findings: [{ description, evidenceA, evidenceB, severity }] }`,
consumed by [004-score-aggregator-doc-writer](../004-score-aggregator-doc-writer/SKILL.md).

## Rules
1. Every inconsistency finding must cite concrete evidence on both sides (file:line, table/column name, or
   JSON key) — never report "seems inconsistent" without the citation.
2. Skip a check instead of penalizing when the artifact needed for comparison is "Not Generated"; do not
   lower a score for a sibling document that simply doesn't exist yet.
3. Database doc and Call Graph JSON never get cross-checked against other documents for this dimension —
   only against themselves (see steps 5–6 above).
