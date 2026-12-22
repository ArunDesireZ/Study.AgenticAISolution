<!--
  RE DETAILS OUTPUT TEMPLATE (Technical Reverse Engineering, one use case per file)
  Owned by: Use Case Generator Agent
  Saved to the use case folder (agents.usecases.output.root)/UC-NNN-{{UC_SLUG}}/RE_Details.md
  Structure follows the optional reference sample (agents.usecases.referenceSample), when present.
  Code references (file:line, class/method names, routes, tables, procedures) ARE expected here.
  Evidence-only: unverified claims are written as [TODO:VERIFY:{path}:{what to check}] and listed under Open Implementation Questions.
  Where a section says "per use case", write it once for this use case and prefix its heading with the UC id.
-->

# {{SOLUTION_NAME}} - {{UC_ID}} {{UC_NAME}} - Technical Reverse Engineering Details

> Generated on: **{{GENERATED_ON}}**

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [API Endpoint Details](#api-endpoint-details)
3. [Request/Response Payload Schemas](#requestresponse-payload-schemas)
4. [Database Schema & Tables](#database-schema--tables)
5. [Code Call Flows](#code-call-flows)
6. [Processing Workflows](#processing-workflows)
7. [Eligibility Rules & Business Logic](#eligibility-rules--business-logic)
8. [Error Handling & Exception Scenarios](#error-handling--exception-scenarios)
9. [Performance Considerations](#performance-considerations)
10. [Mermaid Sequence Diagrams](#mermaid-sequence-diagrams)
11. [Open Implementation Questions](#open-implementation-questions)

---

## Architecture Overview

### Service Architecture

```
{{SERVICE_ARCHITECTURE_TREE}}
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
{{KEY_COMPONENTS_ROWS}}

---

## API Endpoint Details

### Scenario Catalog

{{SCENARIO_CATALOG}}

<!-- Per use case, repeat the block below. -->

### Endpoint {{N}}: {{UC_ID}} {{ENDPOINT_NAME}}

**HTTP Method:** `{{HTTP_METHOD}}`  
**Route:** `{{ROUTE}}`  
**Name:** "{{ENDPOINT_DISPLAY_NAME}}"  
**File Path:** [{{CONTROLLER_FILE}}]({{CONTROLLER_FILE_LINK}}#L{{CONTROLLER_LINE}})

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
{{REQUEST_HEADER_ROWS}}

#### Request Body Schema

```
{{REQUEST_EXAMPLE}}
```

#### Request Body Model ({{REQUEST_TYPE}})

```csharp
{{REQUEST_MODEL_CODE}}
```

#### Response Body Schema (Success)

```json
{{RESPONSE_JSON_EXAMPLE}}
```

#### Response Model ({{RESPONSE_TYPE}})

{{RESPONSE_MODEL_DESCRIPTION}}

#### Processing Flow

{{ENDPOINT_PROCESSING_FLOW}}

---

## Request/Response Payload Schemas

{{PAYLOAD_SCHEMA_SECTIONS}}

<!-- Per payload type (every DTO the use case uses, including base classes and nested DTOs): "### {{TYPE}}", namespace and **File:** link (or assembly name/version when external),
     then a column table: Property | .NET Type | Nullable | JSON / Query / Route Name | Binding | Validation Attributes | Default | Mapped DB Column / SP Parameter.
     Must be exact (names, types, attributes, defaults); never inferred. -->

---

## Database Schema & Tables

{{DATABASE_SECTIONS}}

<!--
  Per schema: "### {{SCHEMA}} Schema - Key Objects".
  Per stored procedure: parameters, tables touched with CRUD operation, key logic, DB document link.
  Per table: "#### {{TABLE}}", **Primary Key**, **Purpose**, and a column table
  (Column | Data Type | Description | Use Case Relevance). Then "#### Supporting Configuration Tables".
  If a use case has no database access, state "Not applicable" with the evidence.
-->

---

## Code Call Flows

{{CODE_CALL_FLOWS}}

<!--
  Per use case: "### Flow {{N}}: {{UC_ID}} {{NAME}}", an indented call tree
  (Controller -> Service -> Repository -> DB/External), then **Key Code Locations:** as [Symbol#line](file) links
  and the call-graph node link.
-->

---

## Processing Workflows

{{PROCESSING_WORKFLOWS}}

<!-- Per use case: "### Workflow {{N}}: {{UC_ID}} {{NAME}}", numbered steps and "Database state after: ...". -->

---

## Eligibility Rules & Business Logic

{{ELIGIBILITY_RULES}}

<!-- Per rule: "### {{UC_ID}} BR-n: {{RULE_NAME}}", how it is determined (source citation), outcome. -->

---

## Error Handling & Exception Scenarios

### Error Response Format

{{ERROR_RESPONSE_FORMAT}}

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
{{ERROR_SCENARIO_ROWS}}

### Retry Logic & Circuit Breaker

{{RETRY_AND_CIRCUIT_BREAKER}}

### Timeout Handling

{{TIMEOUT_HANDLING}}

---

## Performance Considerations

### Database Query Optimization

{{DB_QUERY_NOTES}}

### API Response Times

{{API_RESPONSE_NOTES}}

### Scalability Notes

{{SCALABILITY_NOTES}}

---

## Mermaid Sequence Diagrams

<!-- Per use case: "### {{UC_ID}} {{NAME}} - Success Path" (S1) and one "### {{UC_ID}} {{NAME}} - S{{N}} {{SCENARIO_NAME}}" per scenario with a distinct path (at least one error path),
     plus optional decision-logic flowchart or state diagram. -->

{{SEQUENCE_DIAGRAMS}}

---

## Use Case Logic Trace (business logic, validations, SP / LINQ)

{{LOGIC_TRACE}}

<!-- Scope: only logic inside the use case (no pipeline concerns). Tables with File:Line | Kind | Logic | Scenario for business logic and validations; Line | Logic for the stored-procedure hook (parameters, output, result handling); stored-procedure internals from the database document; LINQ usage with File:Line. -->

---

## Open Implementation Questions

{{OPEN_IMPLEMENTATION_QUESTIONS}}

<!-- Numbered list; each item starts with **[TODO:VERIFY]** and names the use case id. -->
