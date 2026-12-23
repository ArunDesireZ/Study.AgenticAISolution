<!--
  SEQUENCE DIAGRAMS OUTPUT TEMPLATE (one use case per file)
  Owned by: Use Case Generator Agent
  Saved to usecases/UC-NNN-{{UC_SLUG}}/Sequence_Diagrams.md
  Structure follows the uc8 sample (usecases/uc8/output/UC8_Sequence_Diagrams.md).
  Every arrow must be evidenced by source; label with method/endpoint names.
-->

# {{SOLUTION_NAME}} - {{UC_ID}} Sequence Diagrams

> Generated on: **{{GENERATED_ON}}**

## {{UC_ID}}: {{UC_NAME}}

### Diagram {{UC_ID}}.1: {{MAIN_FLOW_TITLE}} ({{HTTP_METHOD}} {{ROUTE}})

```mermaid
{{MAIN_FLOW_DIAGRAM}}
```

---

### Diagram {{UC_ID}}.2: {{ERROR_PATH_TITLE}}

```mermaid
{{ERROR_PATH_DIAGRAM}}
```

---

### Diagram {{UC_ID}}.3: {{DECISION_LOGIC_TITLE}}

```mermaid
{{DECISION_FLOWCHART}}
```

---

### Diagram {{UC_ID}}.4: {{STATE_TRANSITIONS_TITLE}}

```mermaid
{{STATE_DIAGRAM}}
```

<!--
  Diagram .1 (success path) and .2 (at least one error path) are mandatory for every use case.
  Include .3 (flowchart TD for decision logic) and .4 (stateDiagram-v2 for data state changes)
  only when the use case has such logic; omit them otherwise.
  Typical participants: Client, Controller, Application Service, Validator, Repository, Database, External service.
-->
