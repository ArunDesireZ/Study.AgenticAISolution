<!--
  SCORING RUBRIC
  Owned by: Scoring Agent
  Read by: 001-artifact-locator, 002-rubric-evaluator, 003-cross-document-consistency-checker,
  004-score-aggregator-doc-writer. Edit weights/thresholds here only — never hardcode them in a step's SKILL.md.
-->

# Scoring Rubric — Generated Documentation Artifacts

No MCP server or external tool is used to produce these scores. Every formula below operates only on
the Markdown/JSON files already written by the other agents (plus local `git log` metadata for Freshness).

## 1. Dimensions and default weights

| Dimension | Weight | What it measures |
|---|---|---|
| Completeness | 20% | Every required section/key is present and not a bare placeholder. |
| Groundedness / Accuracy | 20% | Density of `[TODO:VERIFY]` / `[NOT FOUND]` / `Not determined from source` markers — proxy for unverified claims. |
| Template Conformance | 20% | Actual headings/keys match the canonical template/schema, in the expected order. |
| Cross-Document Consistency | 20% | Facts (project names, table/column names, routes, method names) agree across sibling artifacts; leaf artifacts (Database doc, Call Graph JSON) are checked for internal self-consistency instead. |
| Freshness | 20% | The artifact's own "Generated/Generated on" date is not older than the last-modified date (via `git log`) of the inputs it depends on. |

`Combined Score (per artifact type) = (Completeness + Groundedness + Template Conformance + Cross-Document Consistency + Freshness) / 5`

Weights are equal by default. To change emphasis, edit the percentages above so they still sum to 100%
and update the divisor/weighted-sum formula in [004-score-aggregator-doc-writer](../SKILL.md) accordingly.

`Overall Solution Score = average of the Combined Score of every artifact type that is NOT "Not Generated"`.

## 2. Score status thresholds

| Combined Score | Status |
|---|---|
| ≥ 90 | Excellent |
| 75–89 | Good |
| 50–74 | Needs Improvement |
| < 50 | Poor |
| n/a (artifact absent) | Not Generated |

## 3. Per-dimension formulas

- **Completeness** = `(sections_present_and_non_placeholder / sections_required) × 100`. A section counts
  0.5 instead of 1 if it exists but its only content is a placeholder marker (`[TODO...]`, `[NOT FOUND]`,
  `Not determined from source`).
- **Groundedness / Accuracy** = `max(0, 100 − 8 × todoMarkerCount − 12 × notFoundMarkerCount)`, clamped to
  `[0, 100]`. Count `[TODO:VERIFY...]`/`[TODO: verify ...]` as `todoMarkerCount` and `[NOT FOUND]`/
  `Not determined from source` as `notFoundMarkerCount`, scoped to the instance being scored.
- **Template Conformance** = `(matched_headings_or_keys / expected_headings_or_keys) × 100`, minus a flat
  10-point penalty (once, not per heading) if the headings that are present are out of the template's order.
- **Cross-Document Consistency** = `(consistent_facts_checked / total_facts_checked) × 100` for checks defined
  in [003-cross-document-consistency-checker](../../003-cross-document-consistency-checker/SKILL.md). Skip
  (do not penalize) a check whose comparison target artifact is itself "Not Generated".
- **Freshness**: compare the artifact's own header date to `git log -1 --format=%cI -- <input path>` for each
  file it depends on (see table below). 100 if generated-on-or-after the newest input; 60 if stale by 1–14
  days; 30 if stale by more than 14 days; 70 (neutral) if git history is unavailable for the artifact or an
  input (never penalize for missing git metadata).

## 4. Per-artifact-type reference

| Artifact Type | Canonical template/schema (read it, don't hardcode its contents here) | Instance path pattern | Multi-instance? | Freshness inputs |
|---|---|---|---|---|
| `architecture` | [generate-architecture-agent/references/template.md](../../../generate-architecture-agent/references/template.md) | `docs/architecture/{Solution}.architecture.md` | No | `docs/dependency-graphs/{Solution}_specs.json`, `docs/dependency-graphs/{Solution}_dependency_graph.dot`, `docs/{DatabaseName}-Database-Document.md` |
| `database` | [database-analysis/003-database-doc-generator/assets/DataBase-Document.md](../../../database-analysis/003-database-doc-generator/assets/DataBase-Document.md) | `docs/{DatabaseName}-Database-Document.md` | No | n/a (source is the live DB; treat as always-fresh unless the user says the schema changed) |
| `callgraph` | JSON schema: `{ summary: {projects, methods, internal_edges, external_calls}, methods: { [key]: {Key, Signature, ReturnType, File, Line, Calls, ExternalCalls} } }` (no Markdown template — see a sample under `docs/call-graphs/`) | `docs/call-graphs/{Solution}.callgraph.json` | No | every `.cs` file under `src/` (use `git log -1 --format=%cI -- src/` for a cheap upper bound) |
| `readme` | [docs/README_Generation_template.prompt.md](../../../../../docs/README_Generation_template.prompt.md) (6 sections) | `docs/readme/{Solution}/{ProjectId}.README.md` | Yes — one per project | the project's own `.csproj` file |
| `usecase` | [usecase-generation/004-usecase-doc-generator/assets](../../../usecase-generation/004-usecase-doc-generator/assets) (`FeatureTemplate.md`, `REDetailsTemplate.md`, `SequenceDiagramsTemplate.md`, `BusinessLogicTemplate.txt`) | `usecases/UC-NNN-{Slug}/{Feature.md,RE_Details.md,Sequence_Diagrams.md,BusinessLogic.txt}` | Yes — one per UC folder | `docs/architecture/{Solution}.architecture.md`, `docs/{DatabaseName}-Database-Document.md`, `docs/call-graphs/{Solution}.callgraph.json` |

Known legacy duplicate: `docs/PurchaseOrder-Architecture.md` is NOT the canonical architecture instance.
If it exists, 001-artifact-locator reports it as a finding (not scored) rather than silently ignoring it.

## 5. Multi-instance averaging

For `readme` and `usecase`, compute Completeness/Groundedness/Template Conformance per instance first, then
average each dimension across instances to get the artifact-type's dimension score. Keep the per-instance
numbers in the scoring document's findings sub-section — never collapse them without keeping the detail.
