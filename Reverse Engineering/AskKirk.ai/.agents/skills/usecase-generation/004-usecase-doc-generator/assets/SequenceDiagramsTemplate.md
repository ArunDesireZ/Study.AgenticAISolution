<!--
  SEQUENCE DIAGRAMS OUTPUT TEMPLATE (one use case per file)
  Owned by: Use Case Generator Agent
  Saved to the use case folder (agents.usecases.output.root)/UC-NNN-{{UC_SLUG}}/Sequence_Diagrams.md
  Structure follows the optional reference sample (agents.usecases.referenceSample), when present.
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

### Diagram {{UC_ID}}.2: {{SCENARIO_ID}} {{SCENARIO_NAME}}

```mermaid
{{SCENARIO_DIAGRAMS}}
```

<!-- Repeat Diagram {{UC_ID}}.N for every scenario with a distinct path (at least one error path). -->

---

### Diagram {{UC_ID}}.N+1: {{DECISION_LOGIC_TITLE}}

```mermaid
{{DECISION_FLOWCHART}}
```

---

### Diagram {{UC_ID}}.N+2: {{STATE_TRANSITIONS_TITLE}}

```mermaid
{{STATE_DIAGRAM}}
```

<!--
  Diagram .1 (success path) is mandatory; add one diagram per scenario with a distinct path (at least one error path).
  Include a flowchart TD for decision logic and a stateDiagram-v2 for data state changes
  only when the use case has such logic; omit them otherwise.
  Typical participants: Client, Controller, Application Service, Validator, Repository, Database, External service.
-->
