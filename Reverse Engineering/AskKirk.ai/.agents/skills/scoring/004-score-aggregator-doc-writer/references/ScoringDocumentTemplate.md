<!--
  SCORING DOCUMENT TEMPLATE
  Owned by: Scoring Agent
  Placeholders {{...}} are filled by 004-score-aggregator-doc-writer. This file defines the skeleton of
  agents.scoring.output.markdown. Per-artifact-type sections are upserted independently — never
  regenerate the whole file from scratch if it already exists; read it, replace only the targeted
  rows/sections, and keep everything else byte-identical. The "Enterprise Readiness Assessment (v2.0)"
  section is the one exception: it is solution-wide and always fully regenerated each run.
-->

# Scoring Document: {{SolutionName}}

| Field | Value |
|---|---|
| Solution | {{SolutionName}} |
| Last Updated | {{LastUpdatedTimestamp}} |
| Overall Solution Score | {{OverallScore}} ({{OverallStatus}}) |
| Dimensions (per Use Case instance) | Completeness, Groundedness/Accuracy, Template Conformance, Cross-Document Consistency, Freshness — equal 20% weight each (see [rubric.md](rubric.md) §1a) |
| v2.0 Enterprise Overall Score | see [Enterprise Readiness Assessment](#enterprise-readiness-assessment-v20) below (rubric.md §1b, 11 weighted dimensions) |

> Overall Solution Score is the average Combined Score across every Use Case instance that is not
> "Not Generated". A UC folder missing from the repo is excluded from this average, not scored 0. The
> v2.0 Enterprise Overall Score is a separate, solution-wide computation — see rubric.md §1b.

## Score Summary

| Artifact Type | Instances Scored | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined Score | Status |
|---|---|---|---|---|---|---|---|---|
| Use Case | {{UseCaseInstanceCount}} | {{UseCaseCompleteness}} | {{UseCaseGroundedness}} | {{UseCaseTemplateConformance}} | {{UseCaseCrossDoc}} | {{UseCaseFreshness}} | {{UseCaseCombined}} | {{UseCaseStatus}} |

(Row value is `Not Generated` across every column when no Use Case instance exists on disk.)

---

## Use Case

### Instances
| UC Folder | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined |
|---|---|---|---|---|---|---|
| {{UseCaseInstancePathN}} | ... | ... | ... | ... | ... | ... |

### Findings
- {{UseCaseFindings}}

---

## Overall Recommendations

{{TopRecommendations}} <!-- top issues across Use Case instances, ordered by estimated score impact -->

---

## Enterprise Readiness Assessment (v2.0)

> Solution-wide, not per-artifact-type — this section is always fully regenerated each run (no partial
> upsert). See [rubric.md](rubric.md) §1b-§9 for every formula, penalty, and classification below.

| Field | Value |
|---|---|
| Overall Score | {{OverallScoreV2}} |
| Readiness Level | {{ReadinessLevel}} |
| Status | {{Status}} |
| Confidence Level | {{ConfidenceLevel}} |
| Go/No-Go Decision | {{GoNoGoDecision}} |

### Dimension Scores

| Dimension | Weight | Score |
|---|---|---|
| Completeness | 15% | {{DimCompleteness}} |
| Accuracy | 5% | {{DimAccuracy}} |
| Consistency | 5% | {{DimConsistency}} |
| Traceability | 15% | {{DimTraceability}} |
| Business Coverage | 5% | {{DimBusinessCoverage}} |
| Technical Coverage | 15% | {{DimTechnicalCoverage}} |
| Dependency Identification | 5% | {{DimDependencyIdentification}} |
| Quality of Evidence | 15% | {{DimQualityOfEvidence}} |
| Testability | 5% | {{DimTestability}} |
| Documentation Quality | 15% | {{DimDocumentationQuality}} |

### Validator Impact

| Category | Count | Penalty |
|---|---|---|
| Critical Findings | {{CriticalFindings}} | {{CriticalPenalty}} |
| Major Findings | {{MajorFindings}} | {{MajorPenalty}} |
| Minor Findings | {{MinorFindings}} | {{MinorPenalty}} |
| **Total Penalty Applied** | | **{{PenaltyApplied}}** |

### Strengths
{{StrengthsList}}

### Weaknesses
{{WeaknessesList}}

### Critical Risks
{{CriticalRisksList}}

### Recommendations
{{V2RecommendationsList}} <!-- each maps 1:1 to a weakness/criticalRisk entry above -->

### Output JSON

```json
{{OutputJsonBlock}} <!-- the exact object also written to agents.scoring.output.json -->
```

## Change Log

| Timestamp | Triggered By | Artifact Type(s) Updated | Legacy Overall Score | v2.0 Overall Score | Readiness Level |
|---|---|---|---|---|---|
| {{ChangeLogTimestamp}} | {{ChangeLogTrigger}} | {{ChangeLogArtifactTypes}} | {{ChangeLogOverallScore}} | {{ChangeLogOverallScoreV2}} | {{ChangeLogReadinessLevel}} |
<!-- Append one row per run. Never delete or edit prior rows. -->
