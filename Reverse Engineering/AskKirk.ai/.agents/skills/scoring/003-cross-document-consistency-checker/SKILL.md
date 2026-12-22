---
name: 003-cross-document-consistency-checker
description: 'Step 3 of the Scoring pipeline. Cross-checks every Use Case folder for internal self-consistency only (Feature.md vs RE_Details.md vs Sequence_Diagrams.md vs BusinessLogic.txt) — this step never reads a Validator Report. Use after 002-rubric-evaluator and before writing the scoring document.'
user-invocable: false
---

# Cross-Document Consistency Checker

## When to Use
Third step of the Scoring Agent pipeline. Needs every UC folder loaded, so run it once per scoring run after
`002-rubric-evaluator`.

## Inputs
- The full instance list from `001-artifact-locator` (to know which UC
  folders exist and can be compared against each other).
- rubric.md §3a (Cross-Document Consistency formula) and §4 (per-type reference).

## Procedure
Run the check for every UC folder; skip (do not penalize) a comparison whose target file is missing.

1. **Use Case internal self-consistency** — within a single UC folder, every scenario the use case claims
   must describe the same outcome everywhere it appears: each `Feature.md` scenario (Given/When/Then) must
   agree with its matching `RE_Details.md` scenario-catalog entry and `Sequence_Diagrams.md` diagram (same
   status code / outcome / branch condition), and `BusinessLogic.txt` must not contradict either. Record
   each scenario pair compared and whether it agreed.

This step compares a UC folder's own four files against each other only — it never opens a Validator Report
and never cross-references Validator findings against the use case. The v2.0 "Business Rules vs Flows"
comparison (Validator Report `"Conflicting"` results and `use_case_gaps[]` against the Use Case docs) is
computed directly by `004-score-aggregator-doc-writer`, which
already has every Validator Report loaded in full — never routed back through this step.

Record `consistent` or `inconsistent` with the exact evidence (`file:line` on both sides, or the quoted
text that disagrees). Compute per UC folder, then average across folders:
`Cross-Document Consistency = (consistent_facts_checked / total_facts_checked) × 100`.

## Output
Per UC folder: `{ crossDocConsistency, findings: [{ description, evidenceA, evidenceB, severity }] }`,
consumed by `004-score-aggregator-doc-writer`, which adds its
own Validator-sourced inconsistencies (§3b-3) on top of this step's output.

## Rules
1. Every inconsistency finding must cite concrete evidence on both sides (file:line or a verbatim quote
   from each of the two files compared) — never report "seems inconsistent" without the citation.
2. Skip a check instead of penalizing when one of the four UC files is missing; do not lower a score for a
   file that was never generated.
3. Never read or reference a Validator Report in this step — the Validator-vs-Use-Case comparison and its
   Critical/Major/Minor classification (rubric.md §6) belong entirely to 004.

