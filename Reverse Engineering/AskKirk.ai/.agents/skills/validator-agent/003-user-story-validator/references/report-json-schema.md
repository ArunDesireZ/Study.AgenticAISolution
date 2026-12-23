# Report JSON Schema and Rating Rules

Input path: `<agents.validator.reports.storyWorkDir>/{story-id}.report.json`, UTF-8.
Final outputs (written by the tool): `{story-id}_Validation_Report.docx` and `.json` in `agents.validator.reports.storyDir` (input plus `generated_on` and `summary`; this JSON is the Scoring Agent input).

Use-case mode (default): input `<agents.validator.reports.workDir>/{endpoint-id}.report.json`; run the tool with `--out-dir <common.paths.validatorDocDir>`; outputs `agents.validator.reports.documentGlob` and `agents.validator.reports.jsonGlob` per endpoint. Field conventions:
- `user_story.id`: endpoint id (Golden Set document name without `_Golden_Set_Rules.docx`).
- `user_story.title`: `Use case coverage of <METHOD route>`.
- `user_story.source`: the use case business-logic files used (`agents.validator.inputs.useCaseGlobs`), separated by `; `. The tool reads them to check every `evidence_quote`.
- `endpoints`: exactly one entry; `relevance` lists each use case and why it matched.
- `results[].evidence`: `UC-xxx BusinessLogic.md, "<section>"`; the verbatim text goes in `evidence_quote`.
- `unmapped_requirements`: business logic the use cases state for this endpoint that no Golden Set rule covers.

## Keys
| Key | Type | Required |
|---|---|---|
| `user_story` | object: `id`, `title`, `source` (file name or `chat`) | yes |
| `purpose` | string | no |
| `report_type` | `use_case` or `user_story` (default `user_story`); selects the report title and wording. Mode A uses `use_case` | no |
| `document_control` | object: `version` (default `1.0`), `status` (default `Draft`), `prepared_by` (default `Validator Agent`), `reviewed_by` (default `Pending`) | no |
| `open_items` | array of strings, decisions or confirmations the report depends on | no |
| `endpoints` | array of `{ "endpoint": "GET /route", "document": "file.docx", "relevance": "why matched" }` | yes |
| `results` | array of result objects | yes |
| `unmapped_requirements` | array of `{ "requirement", "evidence_quote", "note", "recommendation" }`: statements in the evidence with no Golden Set rule behind them (all four required) | no |
| `use_case_gaps` | array of `{ "use_case", "section", "gap_type", "description", "recommendation", "evidence_quote" (optional) }`: items missing or inconsistent inside the use case. `gap_type`: `Missing scenario`, `Missing validation`, `Missing error handling`, `Missing input or output detail`, `Missing business rule or limit`, `Missing section`, `Inconsistent statement`, `Ambiguous wording`, `Other` | no |
| `improvements` | array of `{ "area", "observation", "suggestion", "basis", "evidence_quote" (optional) }`; `basis` is `Use case`, `Code` or `Both` | no |
| `todo_items` | array of `{ "item", "reason", "needed_from", "re_lookup" }`: doubts not tied to one rule. Results rated `To Confirm` are added to the TODO list by the tool and carry their own `re_lookup` | no |
| `overall_assessment` | string | no |

## Result object
`endpoint` (must equal one in `endpoints`), `rule_id`, `rule_name`, `status`, `evidence`, `evidence_quote`, `gap`, `recommendation`, `recommendation_steps`, `suggested_text`, optional `expected` and `impact`.

| Status | Required fields |
|---|---|
| Covered | `evidence`, `evidence_quote` |
| Partially Covered, Conflicting | `evidence`, `evidence_quote`, `gap`, `recommendation`, `recommendation_steps`, `suggested_text` |
| Missing | `evidence` (which sections were searched), `gap`, `recommendation`, `recommendation_steps`, `suggested_text` |
| Not Applicable | `evidence` (why the precondition cannot occur) |
| To Confirm | `gap` (what is unclear), `recommendation` (who must confirm what) |

- `evidence_quote`: text copied verbatim from the evidence file (whitespace and quote marks are normalised). The tool stops if it is not found. A list of quotes is allowed.
- `recommendation`: one-sentence summary. `recommendation_steps`: non-empty array of concrete actions in order. `suggested_text`: proposed wording built only from the Golden Set row, with "(to be confirmed)" where a value is not settled.
- `expected`: the Golden Set text the finding is about (part of the row's `Logic`, status or response); `impact`: what a reader would get wrong. Both are shown under the finding.

## Status values
| Status | Use when |
|---|---|
| Covered | The story states everything the Golden Set row says, or clearly requires the same behavior |
| Partially Covered | The story addresses some parts of the Golden Set row but not all, or states them vaguely |
| Missing | The rule applies to the story's scope and the story says nothing about it |
| Conflicting | The story or use case requires behavior that contradicts the Golden Set row (for example another status code, message, route or field name) |
| Not Applicable | The rule's precondition cannot occur for this story |
| To Confirm | The evidence or the code does not settle the point. It is not rated, raises no finding and is listed in the TODO list. Use it whenever you are in doubt |

## re_lookup (required on every `todo_items` entry and every `To Confirm` result)
`{ "status", "source", "outcome", "quote", "searched" }`. `status` is one of `Settled by RE_Details.md`, `Partly settled by RE_Details.md`, `Not settled by RE_Details.md`, `Not looked up (no RE_Details.md)`. `source` is the repo-relative path of the `RE_Details.md` searched; `outcome` states what the file says. `quote` (verbatim, checked by the tool) is required for settled and partly settled; `searched` (sections searched) is required for not settled. The lookup never changes a rating.

## Computed by the tool (do not write these yourself)
`severity` and `finding_id` on each non-covered result: severity is derived from the status only (Conflicting and Missing = High, Partially Covered = Medium); findings are numbered `F-01`... High first, then by rule id.
Summary: `total_rules_evaluated`, `applicable_rules`, `status_counts`, `by_endpoint`, `finding_count`, `severity_counts`, `unmapped_requirement_count`, `use_case_gap_count`, `improvement_count`, `todo_count`.
Reference numbers: `G-01` (use_case_gaps), `I-01` (improvements), `U-01` (unmapped_requirements), `T-01` (TODO list, results rated To Confirm first). The tool also writes the merged list as `todo` in the final JSON.

## Report layout (the template, fixed)
1. Document Control: report id, type, subject, endpoints, Golden Set baseline with its generation date, evidence files, date, version, status, prepared by, reviewed by.
2. Executive Summary: counts, findings by severity, High findings, overall assessment.
3. Scope and Method: status and severity definitions.
4. Traceability Matrix: per endpoint, rule to cited use cases to status, severity and finding id.
5. Findings: one block per finding with Golden Set expectation, evidence, verbatim quote, gap, impact, recommendation, numbered recommended actions and suggested wording.
6. Rules Without Findings.
7. Content without a Golden Set rule (business logic in the use case with no code behind it).
8. Missed Items Within the Use Case.
9. Business Logic Improvement Opportunities.
10. TODO List (not settled by the evidence).
11. Action Plan: findings, missed items, content without a rule, improvements and TODO items.
12. Open Items and Limitations.
Appendix A Source Documents; Appendix B Revision History.

## Example result
```json
{
  "endpoint": "{{HttpMethod}} {{FullRoute}}",
  "rule_id": "AC-03",
  "rule_name": "Paging parameters",
  "status": "Partially Covered",
  "evidence": "Story section 'Acceptance Criteria' item 2: results are paged.",
  "evidence_quote": "results are paged",
  "gap": "Page size limit and default are not stated.",
  "recommendation": "State the default and maximum page size.",
  "recommendation_steps": ["Read the default and maximum page size from the code.", "Add both values to the section that describes paging."],
  "suggested_text": "If no page size is given the service uses the default page size and never returns more than the maximum page size."
}
```
