<!--
  SCORING DOCUMENT TEMPLATE
  Owned by: Scoring Agent
  Placeholders {{...}} are filled by 004-score-aggregator-doc-writer. This file defines the skeleton of
  docs/scoring/{SolutionName}.scoring.md. Sections are upserted independently per artifact type — never
  regenerate the whole file from scratch if it already exists; read it, replace only the targeted
  rows/sections, and keep everything else byte-identical.
-->

# Scoring Document: {{SolutionName}}

| Field | Value |
|---|---|
| Solution | {{SolutionName}} |
| Last Updated | {{LastUpdatedTimestamp}} |
| Overall Solution Score | {{OverallScore}} ({{OverallStatus}}) |
| Dimensions | Completeness, Groundedness/Accuracy, Template Conformance, Cross-Document Consistency, Freshness — equal 20% weight each (see [rubric.md](rubric.md)) |

> Overall Solution Score is the average Combined Score of every artifact type below that is not
> "Not Generated". An artifact type absent from the repo is excluded from this average, not scored 0.

## Score Summary

| Artifact Type | Instances Scored | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined Score | Status |
|---|---|---|---|---|---|---|---|---|
| Architecture | {{ArchitectureInstanceCount}} | {{ArchitectureCompleteness}} | {{ArchitectureGroundedness}} | {{ArchitectureTemplateConformance}} | {{ArchitectureCrossDoc}} | {{ArchitectureFreshness}} | {{ArchitectureCombined}} | {{ArchitectureStatus}} |
| Database | {{DatabaseInstanceCount}} | {{DatabaseCompleteness}} | {{DatabaseGroundedness}} | {{DatabaseTemplateConformance}} | {{DatabaseCrossDoc}} | {{DatabaseFreshness}} | {{DatabaseCombined}} | {{DatabaseStatus}} |
| Call Graph | {{CallGraphInstanceCount}} | {{CallGraphCompleteness}} | {{CallGraphGroundedness}} | {{CallGraphTemplateConformance}} | {{CallGraphCrossDoc}} | {{CallGraphFreshness}} | {{CallGraphCombined}} | {{CallGraphStatus}} |
| README | {{ReadmeInstanceCount}} | {{ReadmeCompleteness}} | {{ReadmeGroundedness}} | {{ReadmeTemplateConformance}} | {{ReadmeCrossDoc}} | {{ReadmeFreshness}} | {{ReadmeCombined}} | {{ReadmeStatus}} |
| Use Case | {{UseCaseInstanceCount}} | {{UseCaseCompleteness}} | {{UseCaseGroundedness}} | {{UseCaseTemplateConformance}} | {{UseCaseCrossDoc}} | {{UseCaseFreshness}} | {{UseCaseCombined}} | {{UseCaseStatus}} |

(Row value is `Not Generated` across every column when the artifact type has no instance on disk.)

---

## Architecture

### Instances
| Path | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined |
|---|---|---|---|---|---|---|
| {{ArchitectureInstancePath}} | ... | ... | ... | ... | ... | ... |

### Findings
- {{ArchitectureFindings}} <!-- missing sections, TODO/NOT FOUND counts with file:line, inconsistencies with evidence, staleness detail, legacy-duplicate note for docs/PurchaseOrder-Architecture.md if present -->

---

## Database

### Instances
| Path | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined |
|---|---|---|---|---|---|---|
| {{DatabaseInstancePath}} | ... | ... | ... | ... | ... | ... |

### Findings
- {{DatabaseFindings}}

---

## Call Graph

### Instances
| Path | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined |
|---|---|---|---|---|---|---|
| {{CallGraphInstancePath}} | ... | ... | ... | ... | ... | ... |

### Findings
- {{CallGraphFindings}}

---

## README

### Instances
| Path | Completeness | Groundedness | Template Conformance | Cross-Doc Consistency | Freshness | Combined |
|---|---|---|---|---|---|---|
| {{ReadmeInstancePathN}} | ... | ... | ... | ... | ... | ... |

### Findings
- {{ReadmeFindings}}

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

{{TopRecommendations}} <!-- top issues across all artifact types, ordered by estimated score impact -->

## Change Log

| Timestamp | Triggered By | Artifact Type(s) Updated | Overall Score After |
|---|---|---|---|
| {{ChangeLogTimestamp}} | {{ChangeLogTrigger}} | {{ChangeLogArtifactTypes}} | {{ChangeLogOverallScore}} |
<!-- Append one row per run. Never delete or edit prior rows. -->
