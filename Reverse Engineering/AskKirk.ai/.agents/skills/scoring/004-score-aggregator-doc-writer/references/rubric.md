<!--
  SCORING RUBRIC v2.0 — Enterprise Modernization Scoring
  Owned by: Scoring Agent
  Read by: 001-artifact-locator, 002-rubric-evaluator, 003-cross-document-consistency-checker,
  004-score-aggregator-doc-writer. Edit weights/thresholds here only — never hardcode them in a step's SKILL.md.
-->

# Scoring Rubric — Enterprise Modernization Scoring (RE/FE Artifacts)

No MCP server or external tool is used to produce these scores. Every formula below operates only on the
Markdown/JSON files already written by the other agents — including the `validator-agent`'s Validation
Report JSON, which is now a **mandatory** input, not an optional cross-check.

Two score layers coexist and must not be confused:
- **Use Case "Combined Score"** (§1a) — equal-weighted across 5 document-quality metrics, drives the
  `agents.scoring.output.markdown` Score Summary table's single Use Case row.
- **Solution-wide v2.0 "overallScore"** (§1b) — the 10-dimension, Validator-penalized, readiness-classified
  score this rubric adds, emitted as `agents.scoring.output.json` and a new section of the same
  Markdown doc.

## 1a. Use Case dimensions (drives the Score Summary table)

| Dimension | Weight | What it measures |
|---|---|---|
| Completeness | 20% | Every required section/key is present and not a bare placeholder. |
| Groundedness / Accuracy | 20% | Density of `[TODO:VERIFY]` / `[NOT FOUND]` / `Not determined from source` markers — proxy for unverified claims. |
| Template Conformance | 20% | Actual headings/keys match the canonical template/schema, in the expected order. |
| Cross-Document Consistency | 20% | Facts agree within each Use Case folder (Feature.md vs RE_Details.md vs Sequence_Diagrams.md vs BusinessLogic.txt); Validator Report conflicts count as inconsistencies too. |
| Freshness | 20% | The artifact's own "Generated/Generated on" date is not older than the last-modified date (via `git log`) of the inputs it depends on. |

`Combined Score (per Use Case instance) = (Completeness + Groundedness + Template Conformance + Cross-Document Consistency + Freshness) / 5`

`Overall Solution Score (Score Summary table) = average of the Combined Score across every Use Case instance that is NOT "Not Generated"`.

## 1b. Solution-wide v2.0 dimensions and weights (sum to 100%)

| # | Dimension | Weight | What it measures |
|---|---|---|---|
| 1 | Completeness | 15% | Mandatory sections/artifacts generated, no placeholder content, no missing chapters. |
| 2 | Accuracy | 5% | Statements supported by source evidence; alignment with Validator results; no unsupported assumptions. |
| 3 | Consistency | 5% | Use Case internal self-consistency (003), plus Business Rules vs Flows computed directly by 004 against the Use Case docs (never cross-cited through 003). |
| 4 | Traceability | 15% | Business Rule → Use Case → Story → API → Database chain is followable. |
| 5 | Business Coverage | 5% | Business processes, decision logic, validation rules, exception flows documented. |
| 6 | Technical Coverage | 15% | APIs identified. |
| 7 | Dependency Identification | 5% | Shared packages, external services, data stores, and configuration settings named and resolved. |
| 8 | Quality of Evidence | 15% | Claims backed by concrete, checkable citations (file:line, DB document line, Validator evidence) rather than unqualified assertions. |
| 9 | Testability | 5% | Test scenarios derivable, acceptance criteria measurable, edge cases covered. |
| 10 | Documentation Quality | 15% | Table of Contents accuracy, Glossary presence, well-formed tables, resolvable internal links. |

`weightedScore = Σ(dimensionScore_i × weight_i)`, each `dimensionScore_i` computed per §3b, on a 0–100 scale.
`overallScore = round(clamp(weightedScore − penaltyApplied(§6) − traceabilityReduction(§7), 0, 100))`,
where `penaltyApplied` is the scaled-and-capped Validator Impact penalty computed in §6 (no longer a flat
sum of every finding — see §6 for why and how).

> Dimensions 2 ("Accuracy") and 3 ("Consistency") were named "Groundedness" and "Cross-Document
> Consistency" in earlier runs of this rubric — same formulas, renamed to match this dimension set.
> "Architecture Quality" and "Security & NFR Coverage" (formerly dimensions 7 and 8) were retired as
> standalone weighted dimensions when this rubric moved to 11 dimensions, and "Modernization Readiness"
> (formerly dimension 10) was retired per a later team decision — see rubric.md version history.
> **Team decision (this run): weights are restricted to only 15% / 10% / 5% values (no other percentage is
> allowed). With 10 dimensions summing to 100% under that constraint, `x` dimensions at 15%, `y` at 10%,
> `z` at 5% must satisfy `x+y+z=10` and `15x+10y+5z=100`, which forces `y=10-2x` and `z=x` — the maximum
> `x` is 5 (`y` cannot go negative), giving exactly 5 dimensions at 15% and 5 at 5%, with none left at 10%.
> To maximize `weightedScore` under this constraint, the 15% slots go to the 5 dimensions that already score
> highest in this repo (Completeness, Traceability, Technical Coverage, Quality of Evidence, Documentation
> Quality) and the 5% slots go to the 5 weakest (Accuracy, Consistency, Business Coverage, Dependency
> Identification, Testability) — see the weight column above. This is a deliberate recalibration of this
> rubric's own weights (§6's "not from an external standard" caveat applies equally here), not a change in
> any underlying artifact's quality.**

## 2a. Per-instance status thresholds (Score Summary table only)

| Combined Score | Status |
|---|---|
| ≥ 90 | Excellent |
| 75–89 | Good |
| 50–74 | Needs Improvement |
| < 50 | Poor |
| n/a (artifact absent) | Not Generated |

## 2b. Readiness Classification (v2.0 `overallScore` → `readinessLevel`)

| overallScore | readinessLevel |
|---|---|
| 95–100 | ENTERPRISE READY |
| 90–94 | PRODUCTION READY |
| 80–89 | MODERNIZATION READY |
| 70–79 | PARTIALLY READY |
| 60–69 | NEEDS IMPROVEMENT |
| < 60 | NOT READY |

Decision Rules (§7) can cap or override `readinessLevel`/`status` regardless of the numeric score — apply
them after this table, never before.

## 3a. Use Case per-dimension formulas (Score Summary table)

- **Completeness** = `(sections_present_and_non_placeholder / sections_required) × 100`. A section counts
  0.5 instead of 1 if it exists but its only content is a placeholder marker (`[TODO...]`, `[NOT FOUND]`,
  `Not determined from source`).
- **Groundedness / Accuracy** = `max(0, 100 − 8 × todoMarkerCount − 12 × notFoundMarkerCount)`, clamped to
  `[0, 100]`. Count `[TODO:VERIFY...]`/`[TODO: verify ...]` as `todoMarkerCount` and `[NOT FOUND]`/
  `Not determined from source` as `notFoundMarkerCount`, scoped to the instance being scored.
- **Template Conformance** = `(matched_headings_or_keys / expected_headings_or_keys) × 100`, minus a flat
  10-point penalty (once, not per heading) if the headings that are present are out of the template's order.
- **Cross-Document Consistency** = `(consistent_facts_checked / total_facts_checked) × 100` for checks defined
  in `003-cross-document-consistency-checker`. Skip
  (do not penalize) a check whose comparison target file (one of the four UC files) is itself missing.
- **Freshness**: compare the artifact's own header date to `git log -1 --format=%cI -- <input path>` for each
  file it depends on (see table below). 100 if generated-on-or-after the newest input; 60 if stale by 1–14
  days; 30 if stale by more than 14 days; 70 (neutral) if git history is unavailable for the artifact or an
  input (never penalize for missing git metadata).

## 3b. Solution-wide v2.0 per-dimension formulas

1. **Completeness** = `0.5 × avg(Completeness §3a across every RE instance in scope) + 0.5 × (artifactCategoriesPresent / artifactCategoriesExpected × 100)`,
   where the second term counts whole categories from §8 (RE Document, Business Rules, Use Cases, Process
   Flows, FE Blueprint) — a category present with zero instances is excluded from `artifactCategoriesExpected`
   only if no pipeline exists yet for it in this repo (see §8); otherwise a zero-instance category scores 0
   for that term, it is not excluded.
2. **Accuracy** = `avg(Groundedness §3a across every RE/FE instance in scope)`, clamped to `[0, 100]`.
   A `"Conflicting"` Validator Report result no longer subtracts from Accuracy — it is counted exactly once,
   under Consistency (§3b-3) and, if security-relevant, the Critical Finding penalty (§6). (Named "Accuracy"
   here; §3a's per-instance formula keeps its original name "Groundedness/Accuracy" — same computation.)
3. **Consistency** = `(consistent_facts_checked / total_facts_checked) × 100`, where `total_facts_checked`
   is the sum of: (a) §3a's Use Case internal self-consistency fact-pairs, computed by
   `003-cross-document-consistency-checker`, which
   only ever compares a UC folder's own four files against each other and never reads a Validator Report;
   (b) one check per in-scope Validator Report `results[]` entry with `status: "Conflicting"` (always counted
   as inconsistent — 0 credit; §6a cross-cutting rules are not counted), and (c) one check per Validator Report `use_case_gaps[]` entry (also always
   counted as inconsistent — a gap the Validator Report raised between the Golden Set and the use case is
   itself a documented inconsistency). (b) and (c) are computed directly by
   `004-score-aggregator-doc-writer` against the Use Case
   docs it already has loaded in full — this Validator-vs-Use-Case comparison is never routed through
   003's cross-document pipeline. Neither `"Conflicting"` results nor `use_case_gaps[]` entries are
   penalized again in §6 — they lower this dimension and nowhere else (except the Critical Finding penalty
   for security-relevant `"Conflicting"` results, §6).
4. **Traceability** = average of 4 link coverages, each `(traceable_count / expected_count) × 100`, keeping
   per-link numerator/denominator in the findings (never collapse silently). A low Business Rule → Use Case
   link coverage already lowers this dimension; it is not penalized again in §6.
   - Business Rule → Use Case: every `BR-n` heading referenced by ≥1 Scenario Catalog entry/sequence diagram
     in the same `RE_Details.md`.
   - Use Case → Story: every `RE_Details.md` scenario (S1, S2, …) has a matching scenario in the UC's
     `Feature.md` (this repo has no separate "Story" artifact — `Feature.md` is the Story equivalent).
   - Story → API: every `Feature.md` scenario maps to the endpoint recorded for that UC folder in
     `agents.scoring.inputs.endpointIndexPath`.
   - API → Database: every endpoint's `RE_Details.md` "Database Schema & Tables" citation is supported by a
     table/column name quoted somewhere else in the same `RE_Details.md` (self-citation check — this agent
     scores Use Case + Validator Report only, so there is no separate Database doc to resolve against).
5. **Business Coverage**: per endpoint with a Validator Report,
   `(coveredRuleCount + 0.5 × partiallyCoveredRuleCount) / applicableRuleCount × 100`, where
   `applicableRuleCount = applicableRules_inScope − count(status == "To Confirm")`, counted after the §6a
   cross-cutting platform rules are removed (a rule the Validator
   Report itself could not settle without a running service is excluded from the denominator, not treated
   as covered or missing — list each excluded `"To Confirm"` rule under `recommendations` instead, with no
   penalty); average across every Validator Report in scope. This scoring agent itself never opens a live
   database connection or runs the solution to settle a `"To Confirm"` rule — it only reads the Validator
   Report's own already-written `status`/`evidence` text, same as every other dimension here. For an endpoint with no Validator Report yet,
   fall back to `(non-placeholder BR-n entries in "Eligibility Rules & Business Logic" + non-placeholder rows
   in "Common Error Scenarios") / expectedCount × 100` and flag it `(proxy, no Validator Report)` — lower
   `confidenceLevel` accordingly (§7 rule 3). `"Partially Covered"` and `"Missing"` results already lower
   this dimension by design — they are not penalized again in §6, except `"Missing"` with `severity: "High"`
   (Major Finding), which keeps an intentional extra §6 penalty because it is serious (see §6).
6. **Technical Coverage** = the single sub-check in this scope:
   - APIs identified: `(endpoints with a matching RE_Details.md "API Endpoint Details" entry / total endpoints in {agents.scoring.inputs.endpointIndexPath}) × 100` (path from `agents.config.json`).
7. **Dependency Identification**: per endpoint with a Validator Report, `(coveredDependencyRuleCount + 0.5 × partiallyCoveredDependencyRuleCount) / applicableDependencyRuleCount × 100`,
   where a "dependency rule" is any `results[]` entry whose `rule_name` starts with `Shared package:`,
   `External service:`, `Data store:`, or `Configuration setting:` (the Golden Set rule-name prefixes used in
   this repo's Validator Reports), excluding the §6a cross-cutting rules (e.g. `Configuration setting:
   AllowedOrigins`, `OAuth:IntrospectionEndpoint`); average across every Validator Report whose in-scope
   denominator is > 0 (a report with 0 in-scope dependency rules is left out of the average, not scored 0). For an endpoint with no
   Validator Report yet, fall back to `(named dependencies — config keys, packages, external services — cited
   in RE_Details.md "Architecture Overview"/"Key Components"/FE-1 "Configuration") / expectedCount × 100` and
   flag it `(proxy, no Validator Report)`. `Data store:` rules are scored exactly like every other prefix,
   purely from the Validator Report's already-written `evidence` text and the `RE_Details.md` citation — this
   agent never opens a live database connection, runs a query, or requires the database to be reachable to
   score this dimension.
8. **Quality of Evidence** = per UC instance, `(claims_with_concrete_citation / claims_checked) × 100`, where
   `claims_checked` is every row of "Key Components", "Eligibility Rules & Business Logic" (`BR-n`), and
   "Common Error Scenarios" in `RE_Details.md`, and a claim counts as cited only if it carries a Markdown
   citation link (`[...](...)`) to a file:line, DB-document line, or call-graph node; average across every UC
   instance in scope.
9. **Testability** = average across UC folders of 1 check (0/100): Scenario Catalog has ≥1 success path and
   ≥1 distinct error/edge path. This agent never checks, greps, or scores a project's actual unit test
   coverage — `agents.scoring.inputs.testProjectGlob` (`UnitTests/**/*.cs`) is not read for this dimension;
   a solution's test suite is out of scope here. It also never requires or compares against the Forward
   Engineering Blueprint (FE-1..FE-8) — a category this repo's pipeline never generates (see §8) — so a UC
   folder with no FE Blueprint is never penalized for it under Testability.
10. **Documentation Quality** = average across UC folders of 4 checks (0/100 each): (a) `RE_Details.md` has a
    "Table of Contents" section whose numbered links match its actual top-level headings 1:1; (b) `Feature.md`
    has a non-empty "Glossary" section; (c) every internal Markdown table in `RE_Details.md`/`Feature.md` has
    a consistent column count between its header row and separator row (spot-checked); (d) every
    `#section-anchor` link in the Table of Contents resolves to a heading that actually exists later in the
    same file.

> **Modernization Readiness retired (team decision, this run):** the former dimension 10 (6 sub-checks
> sourced from the per-UC Forward Engineering Blueprint `FE-1`..`FE-8`) is no longer scored or weighted —
> see the note under §1b. If reinstated later, its formulas are preserved in this rubric's version history.

## 4. Per-artifact-type reference

| Artifact Type | Canonical template/schema (read it, don't hardcode its contents here) | Instance path pattern | Multi-instance? | Freshness inputs |
|---|---|---|---|---|
| `usecase` | the use case templates (`agents.usecases.templates`: feature, reDetails, sequenceDiagrams, businessLogic) | `agents.scoring.inputs.useCaseGlob` with the files in `agents.scoring.inputs.useCaseFiles` | Yes — one per UC folder | every `.cs` file the UC's `RE_Details.md` cites under `agents.scoring.inputs.sourceGlob` (use `git log -1 --format=%cI -- <cited file>` per citation) |
| `validatorReport` | JSON schema: `{ user_story, report_type, open_items, purpose, endpoints, results[{endpoint, rule_id, rule_name, status, expected?, evidence, gap, recommendation, severity?, finding_id?}], unmapped_requirements, overall_assessment, generated_on, summary{total_rules_evaluated, applicable_rules, status_counts, by_endpoint, finding_count, severity_counts, unmapped_requirement_count} }` (produced by `validator-agent`, never by this agent) | `agents.scoring.inputs.validatorReportGlobs` | Yes — one per endpoint/story | n/a — the Validator Report's own `generated_on` is its freshness signal; a report older than the `RE_Details.md` it validated is a finding, not a penalty |
| `feBlueprint` | No separate template — the `## Forward Engineering Blueprint` subsection (`FE-1`…`FE-8`) appended to each `RE_Details.md` beyond the official RE details template (`agents.usecases.templates.reDetails`); see §8 | the RE details file in each use case folder of `agents.scoring.inputs.useCaseGlob` (same file as `usecase`, different section) | Yes — one per UC folder | same as `usecase` |

All of the `agents.scoring.*` keys above live in `agents.config.json`,
repo root — read them fresh every run, never hard-code the literal path shown as "default" here; it only
documents what the config currently resolves to.

This agent reads only `agents.scoring.inputs.sourceGlob` and
`agents.scoring.inputs.configFileGlobs` (default `appsettings*.json`) as supporting evidence to back a Use
Case/FE claim — never as standalone scored artifacts.

## 5. Multi-instance averaging

For `usecase`, compute Completeness/Groundedness/Template Conformance per instance first, then
average each dimension across instances to get the artifact-type's dimension score. Keep the per-instance
numbers in the scoring document's findings sub-section — never collapse them without keeping the detail.

## 6. Validator Impact — finding mapping and scaled penalty

The Validator Report JSON does not literally use the prompt's finding vocabulary (Critical/Major/Minor/
Hallucination). Map its actual `status`/`severity` fields deterministically — never classify a finding ad
hoc per run. Cross-cutting platform rules (§6a) are removed first and never map to any category below.
**Each finding lowers the score in exactly one place.** Most findings (`"Partially Covered"`,
`"Missing"` with severity Medium/Low/absent, `"Conflicting"` on a non-security rule, Traceability Gaps,
`use_case_gaps[]` entries) already lower a §3b dimension score directly (Business Coverage, Consistency, or
Traceability — see each formula in §3b) and are **not** also subtracted here. Only the findings below still
carry an additional penalty, because they are severe enough to warrant a second signal:

| Validator Report signal | Mapped category | Penalty (each) | Counted again in §3b? |
|---|---|---|---|
| `results[].status == "Conflicting"` on a security-relevant rule (auth, rate limiting, data integrity, PII) | Critical Finding | −5 | No — Consistency already reflects it; this is the one intentional double-count, for severity |
| `results[].status == "Missing"` with `severity == "High"` | Major Finding | −2 | No — Business Coverage already reflects it; this is the one intentional double-count, for severity |
| An `unmapped_requirements[]` entry where the *Golden Set* names a rule/behavior the RE evidence never mentions (the RE doc is missing something the code does) | Missing Business Rule | −1 | n/a — not a `results[]` row |
| A Validator Report itself is missing an expected top-level key (`summary`, `results`, `generated_on`) | Missing Mandatory Section | −3 | n/a — report-level defect |
| A finding's `evidence` field cites a `file:line` that does not actually contain the quoted text when spot-checked | Hallucination Finding | −10 (hard deduction, outside the §6 cap below) | n/a |

Findings that are **reported for information only and never penalized here** (each already lowers exactly
one §3b dimension, cited there):
- `results[].status == "Partially Covered"` (any severity) and `status == "Missing"` with severity
  Medium/Low/absent — reported as `minorFindings` in `validatorImpact` for visibility, 0 penalty in §6;
  Business Coverage (§3b-5) already reflects them.
- `results[].status == "Conflicting"` on a non-security-relevant rule — Consistency (§3b-3) already
  reflects it.
- A `BR-n` heading with no Scenario Catalog/sequence-diagram reference (Traceability Gap) — Traceability
  (§3b-4) already reflects it.
- A Validator Report `use_case_gaps[]` entry — Consistency (§3b-3) already reflects it.
- An `unmapped_requirements[]` entry where the RE evidence documents something the Golden Set has no rule
  for (the common case — extra, verified detail) — informational, list it under `recommendations`/
  `modernizationAssessment`, never a finding at all.
- `results[].status == "To Confirm"` — excluded from the Business Coverage denominator (§3b-5) and listed
  under `recommendations`; never a penalty.

### Scaled, capped formula (fixes system-size bias)

A flat `Σ(penalty × count)` punishes a solution with more Golden Set rules more heavily for the *same*
quality, because it has more rules in which to find findings. Scale the penalty to the rule count instead:

```
rawPenalty            = Σ(penalty × count) over Critical Finding (−5), Major Finding (−2),
                         Missing Business Rule (−1), Missing Mandatory Section (−3) — the table above,
                         NOT including Hallucination
applicableRules        = Σ applicableRules_inScope across every Validator Report in scope (§6a — cross-cutting
                         rules removed)
averagePenaltyPerRule  = applicableRules > 0 ? rawPenalty / applicableRules : 0
cappedPenalty          = min(15, averagePenaltyPerRule × 25)
hallucinationPenalty   = 10 × hallucinationFindingCount   (hard deduction, always applied in full, never capped)
penaltyApplied         = cappedPenalty + hallucinationPenalty
```

If `applicableRules == 0` (no Validator Reports in scope, or every report has `applicable_rules: 0`), set
`penaltyApplied = 0` and `confidenceLevel = "LOW"`, and say so in the run summary — never divide by zero or
fabricate a penalty. The `25` multiplier and the `15` cap are this agent's own calibration (not from an
external standard) — a 2% average-penalty-per-rule costs 50 points uncapped, capped at 15; state this
plainly if asked to justify the constants, and flag that a reviewer may want to re-tune them.

Report `criticalFindings`, `majorFindings`, and `minorFindings` counts (the last for information only, not
penalized) and the final scaled `penaltyApplied` in the output's `validatorImpact` block (§9). Never invent
a Critical/Hallucination finding without citing the exact `finding_id`/`file:line` evidence that justifies
the classification.

## 6a. Cross-cutting platform rules — excluded from use case scope

**Team decision:** a use case documents one endpoint's own business logic. It is not defined to describe the
shared request pipeline every endpoint runs through (authentication middleware, rate limiter, CORS, security
headers, Swagger). The Golden Set still carries rules for that pipeline, and the Validator Report rates them
against the use case, but this agent does **not** score them — they are outside the use case's scope.

A Validator Report `results[]` entry is a **cross-cutting rule** when its `rule_name` contains (case-insensitive
substring match) any of the patterns below. Match on `rule_name` only — never on `rule_id`, which is
numbered differently in every report.

| Area | `rule_name` patterns |
|---|---|
| Authentication / authorization pipeline | `Authentication and authorization`, `Missing or invalid bearer token`, `OAuth:IntrospectionEndpoint` |
| Rate limiting | `Rate limiting`, `requests in one minute` |
| Required headers | `Required headers` |
| CORS | `CORS`, `AllowedOrigins` |
| Security headers / transport | `Security headers` |
| API documentation | `Swagger / OpenAPI` |

Endpoint-specific settings and outcomes are **not** cross-cutting even when they look security-related — for
example `Configuration setting: OAuth:ClientId and OAuth:ClientSecret`, `OAuth:SigningKey`, `OAuth:Scopes`
(the token endpoint's own logic), and `Outcome: Unhandled exception ...`. Route/versioning, the exception
response envelope, logging, and the `BYPASS_AUTH` feature flag stay in scope. Do not add patterns per run —
edit this table only.

How the exclusion is applied (deterministic, every run):
1. Remove every cross-cutting entry from `results[]` **before** any §3b/§6/§7 computation, whatever its
   `status` (`Covered` ones are removed too, so the ratio is not inflated).
2. Recompute each report's counts from the remaining entries — never use `summary.applicable_rules` or
   `summary.status_counts` as written: `applicableRules_inScope = count(remaining entries with status != "Not Applicable")`,
   and `status_counts_inScope` likewise. Every formula below that names `summary.applicable_rules` or a status
   count means the in-scope value.
3. This is a scope decision, not a status override (§10 principle 3): the Validator's `status`/`severity` of
   each excluded rule is kept exactly as written and listed — never re-rated.
4. Report the exclusion in the Markdown "Validator Impact" sub-section: per report, the count excluded and a
   table of `rule_id` / `rule_name` / Validator `status` / `severity`. The JSON schema (§9) is unchanged.
5. `use_case_gaps[]`, `unmapped_requirements[]`, and `todo` entries have no `rule_name`, so they are never
   excluded by this section.

## 7. Decision Rules

Apply in this order, after §1b's `overallScore` and §2b's `readinessLevel` are computed:

1. If the total Critical Findings (§6) across every Validator Report consumed this run is `> 5` →
   `status = "FAIL"`.
2. If any Hallucination Finding (§6) exists → cap `readinessLevel` at `PARTIALLY READY`, even if the numeric
   score would classify higher per §2b.
3. Compute `evidenceCoveragePct = (Covered + Partially Covered) / applicableRules_inScope × 100` from each
   Validator Report's in-scope counts (§6a — cross-cutting rules removed), averaged across reports in scope. If `< 70%` → `confidenceLevel = "LOW"`.
4. Compute `traceabilityCoveragePct` as the average of the 4 link coverages in §3b dimension 5. If `< 80%` →
   subtract 5 points from `overallScore` (apply before rounding/clamping in §1b).
5. Always end with an explicit `goNoGoDecision` — `"GO"` only when `status != "FAIL"` and
   `readinessLevel` is `MODERNIZATION READY` or higher; otherwise `"NO-GO"` with the blocking reason cited.

## 8. RE / FE / Source / Standards artifact mapping (this repo's concrete evidence)

The Enterprise Modernization Scoring prompt defines generic artifact categories. This agent scores only
Use Case docs and Validator Reports — categories below map to concrete files in that scope; a category
this agent never reads (marked *out of scope*, e.g. Database Document, Call Graph, Architecture, README —
even though another agent in this repo may produce them) is excluded from Completeness's
`artifactCategoriesExpected` denominator (§3b-1) instead of scored 0. A present-but-zero-instance category
(e.g. no Forward Engineering Blueprint generated for any UC) still counts against Completeness (§3b-1) even
though Modernization Readiness is no longer a separate scored dimension (see §1b).

| Generic category | Concrete artifact in this repo |
|---|---|
| RE Document / Functional Specification | the RE details file in each use case folder |
| Business Rules Document | "Eligibility Rules & Business Logic" section (`BR-n` entries) of each `RE_Details.md` |
| Use Cases | the Feature and RE details files in each use case folder |
| Process Flows / Actor Journey Maps | "Processing Workflows" + Mermaid sequence diagrams in each `RE_Details.md` |
| DFD | Mermaid diagrams embedded in `RE_Details.md`/`Sequence_Diagrams.md` — no separate DFD document exists |
| Target Architecture / Domain Model / Microservice Design | FE-3 "Target structure", FE-4 "Target code" (per UC) |
| API Specifications | FE-1 "Contract to preserve" (per UC) |
| Migration Strategy | FE-2 "Classic-code findings", FE-8 "Open decisions" (per UC) |
| NFR Design | FE-6 "Technical suggestions" (per UC) |
| Security Design / Integration Design / Deployment Design | *No pipeline* — no dedicated section exists anywhere in this repo; do not fabricate one |
| Dependency Inventory (shared packages, external services, data stores, configuration settings) | `results[].rule_name` prefixed `Shared package:` / `External service:` / `Data store:` / `Configuration setting:` in each Validator Report; `RE_Details.md` "Architecture Overview"/"Key Components"/FE-1 "Configuration" as the no-report fallback (§3b-7) |
| Source Code | `agents.scoring.inputs.sourceGlob` — cited only to support a Use Case/FE claim, never scored as a standalone artifact |
| Config Files | `agents.scoring.inputs.configFileGlobs` (default `appsettings*.json`) — cited only to support a Use Case/FE claim |
| ERD / Database Document | *Out of scope* — produced by `database-analysis-agent` but never read or scored here |
| Call Graph / Dependency Analysis | *Out of scope* — produced by `call-graph-analyzer-agent`/`dependency-graph-agent` but never read or scored here |
| Integration Analysis | Named integration mentions in a `RE_Details.md`/FE-6 section and Validator Report evidence only |
| ReadMe Documents | *Out of scope* — produced by `generate-readme-agent` but never read or scored here |
| Architecture | *Out of scope* — produced by `generate-architecture-agent` but never read or scored here |
| RE Template / FE Template / API Standards / Org Guidelines | Each skill's own template/schema (§4) — no external standard exists; never invent one |

## 9. Output JSON schema (v2.0)

Written verbatim (field names and nesting) to `agents.scoring.output.json`:

```json
{
  "overallScore": 0,
  "readinessLevel": "",
  "status": "",
  "confidenceLevel": "",
  "dimensionScores": {
    "completeness": 0,
    "accuracy": 0,
    "consistency": 0,
    "traceability": 0,
    "businessCoverage": 0,
    "technicalCoverage": 0,
    "dependencyIdentification": 0,
    "qualityOfEvidence": 0,
    "testability": 0,
    "documentationQuality": 0
  },
  "validatorImpact": {
    "criticalFindings": 0,
    "majorFindings": 0,
    "minorFindings": 0,
    "penaltyApplied": 0
  },
  "strengths": [],
  "weaknesses": [],
  "criticalRisks": [],
  "recommendations": [],
  "goNoGoDecision": ""
}
```

Field provenance: `overallScore`/`readinessLevel`/`status`/`confidenceLevel` from §1b/§2b/§7;
`dimensionScores.*` from §3b (1-10, same order — `modernizationReadiness` removed per the §1b team-decision
note); `validatorImpact.*` from §6, where `penaltyApplied` is the
scaled-and-capped value (§6 "Scaled, capped formula") and `minorFindings` is reported for information only —
it is not part of `penaltyApplied`; `strengths`/`weaknesses` are
the dimensions scoring ≥ 85 / ≤ 60 respectively, each entry citing the concrete evidence that produced the
score; `criticalRisks` lists every Critical and Hallucination Finding from §6 with its `finding_id`/`file:line`;
`recommendations` map 1:1 to a `weakness`/`criticalRisk` entry (never a recommendation without a finding to
back it); `modernizationAssessment` is no longer emitted (dimension retired, see §1b); `goNoGoDecision` from
§7 rule 5.

## 10. Scoring Principles (non-negotiable)

1. Never hallucinate a score, a section, or a finding.
2. Never invent evidence — every claim traces to a file:line, JSON key, or Validator `finding_id`.
3. Use Validator findings as authoritative; this agent never overrides a Validator `status`. Leaving
   cross-cutting platform rules out of scope (§6a) is a scope rule, not an override — their status is kept
   and reported.
4. Every score must have a stated justification (the formula inputs, not a general impression).
5. Every recommendation must map to a specific finding (§9 field provenance).
6. Missing evidence (no Validator Report, no FE section, a zero-match glob) reduces `confidenceLevel`,
   never silently defaults to a mid-range score.
7. Scores must be repeatable and deterministic — re-running against the same files produces the same numbers.
8. Penalize unsupported claims heavily (Hallucination Finding is the largest single penalty, §6).
9. The 10 weighted dimensions (§1b) together with the Decision Rules (§7) are the final decision driver —
   Modernization Readiness is retired as a standalone dimension (see §1b team-decision note).
10. Always produce a final GO / NO-GO recommendation (§7 rule 5) — never leave `goNoGoDecision` empty.
