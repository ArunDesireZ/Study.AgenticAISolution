<!--
  FEATURE OUTPUT TEMPLATE (functional, one use case per file)
  Owned by: Use Case Generator Agent
  Saved to usecases/UC-NNN-{{UC_SLUG}}/Feature.md
  Structure follows the uc8 Feature sample (usecases/uc8/output/UC8_Feature.md).
  Functional content only: no performance, security, or scalability requirements.
  Unverified claims are written as [TODO:VERIFY:{path}:{what to check}] and also listed under Open Items.
-->

# {{SOLUTION_NAME}} - {{UC_ID}} Feature: {{FEATURE_TITLE}}

> Generated on: **{{GENERATED_ON}}**

## Executive Summary

{{EXECUTIVE_SUMMARY}}

---

## {{UC_ID}} Feature: {{FEATURE_TITLE}}

### Feature Description

{{FEATURE_DESCRIPTION_INTRO}}

{{FEATURE_CAPABILITIES}}

### Acceptance Criteria

{{ACCEPTANCE_CRITERIA}}

<!--
  Per criterion (AC1, AC2, ...), one per validation rule, business rule, alternate flow, or data effect:

  #### {{UC_ID}}-AC{{N}}: {{CRITERION_TITLE}}
  **Given** {{PRECONDITION}}
  **When** {{ACTION}}
  **Then** the system shall:
  - {{EXPECTED_BEHAVIOR_1}}
  - {{EXPECTED_BEHAVIOR_2}}

  [TODO:VERIFY:{path}:{what to check}]   (only if evidence is missing)
-->

---

## Technical Notes & Considerations

### Architecture & Integration Points

{{ARCHITECTURE_NOTES}}

### Exception Scenarios

{{EXCEPTION_SCENARIOS}}

### Data Model Relationships

```
{{DATA_MODEL_TREE}}
```

### Configuration & Settings

{{CONFIGURATION}}

---

## Open Items

{{OPEN_ITEMS}}

---

## Glossary

| Term | Definition |
|------|-----------|
{{GLOSSARY_ROWS}}
