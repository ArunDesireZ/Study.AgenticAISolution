<!--
Plain-English business logic document, one per use case (one endpoint).
Remove this comment and every {{...}} placeholder when filling the template.
Keep every table as a Markdown pipe table (header row + separator row), one row per line, no line breaks inside a cell.
Allowed technical wording: endpoint name, HTTP method, route, request/response field names exactly as sent on the wire, plain-English data types, stored procedure name, its parameter names and its error numbers.
Not allowed: file names or paths, line numbers, class/method/variable names, .NET type names, attribute names, database table/column names, SQL or other code snippets.
Validation rules and stored procedure logic are described in plain English (what is checked and what the caller gets), never as code.
Data types in plain English: Text, Text (up to N characters), Whole number, Large whole number, Small whole number, Decimal number, True/false, Date and time, List of ..., Group of fields.
-->

# {{SOLUTION_NAME}} - Business Logic ({{UC_ID}})

Generated on: {{GENERATED_ON}}

{{INTRODUCTION}}

## {{UC_NUMBER}}. {{UC_NAME}}

### Endpoint details

| Item | Detail |
|---|---|
| Use case | {{UC_ID}} - {{UC_NAME}} |
| Endpoint name | {{ENDPOINT_NAME}} |
| Request method | {{HTTP_METHOD}} |
| Route | {{ROUTE}} |
| What it does | {{ENDPOINT_SUMMARY}} |
| Information is sent as | {{REQUEST_FORMAT}} |
| Answer is returned as | {{RESPONSE_FORMAT}} |
| Reads or changes data | {{CHANGES_DATA}} |

#### Status codes returned

| Status | Meaning | When it is returned | Message shown to the caller |
|---|---|---|---|
{{STATUS_CODE_ROWS}}

### Request payload

{{REQUEST_INTRO}}

| Field name | Data type | Required | Allowed values and rules | Default | Description |
|---|---|---|---|---|---|
{{REQUEST_FIELD_ROWS}}

### Response payload

#### Answer envelope (the outer layer of every answer)

| Field name | Data type | Description |
|---|---|---|
{{ENVELOPE_FIELD_ROWS}}

#### Answer data

{{RESPONSE_INTRO}}

{{RESPONSE_DATA_TABLES}}

<!--
RESPONSE_DATA_TABLES: one sub-section per group of fields, each shaped like this
(use "####" heading with the group name in plain English):

#### {{GROUP_NAME}}

| Field name | Data type | Can be empty | Rules on the value | Description |
|---|---|---|---|---|
| {{FIELD}} | {{TYPE}} | {{YES_NO}} | {{RULES}} | {{DESCRIPTION}} |
-->

### Validation rules

{{VALIDATION_INTRO}}

| Rule | Scenario | Applies to | Check (in plain English) | What happens when it fails |
|---|---|---|---|---|
{{VALIDATION_ROWS}}

### Stored procedure details

{{STORED_PROCEDURE_INTRO}}

<!--
STORED_PROCEDURE_INTRO: when the use case does not use the data store, write one sentence saying so and drop the sub-sections below.
Otherwise repeat the sub-sections below once per stored procedure the use case calls.
-->

#### {{PROCEDURE_NAME}}

| Item | Detail |
|---|---|
| Procedure name | {{PROCEDURE_NAME}} |
| Database | {{PROCEDURE_DATABASE}} |
| Data it works with | {{PROCEDURE_DATA_USED}} |
| What it does | {{PROCEDURE_SUMMARY}} |
| Reads or changes data | {{PROCEDURE_DATA_EFFECT}} |
| Information it returns | {{PROCEDURE_RETURNS}} |

##### Input values

| Parameter | Data type | Required | Default | Description |
|---|---|---|---|---|
{{PROCEDURE_INPUT_ROWS}}

##### Result code (output value)

| Parameter | Data type | Value | Meaning |
|---|---|---|---|
{{PROCEDURE_OUTPUT_ROWS}}

##### Checks and logic inside the procedure

{{PROCEDURE_LOGIC_STEPS}}

##### How the service uses the result

{{PROCEDURE_RESULT_HANDLING}}

### Purpose

{{PURPOSE}}

### Who uses it

{{USERS}}

### How it works

{{HOW_IT_WORKS}}

### Scenarios

| Scenario | Name | When it happens | What the caller receives |
|---|---|---|---|
{{SCENARIO_ROWS}}

### Rules

{{RULES}}

### Calculation rules

{{CALCULATIONS}}

### Outcomes

| Scenario | Outcome | Status | Message |
|---|---|---|---|
{{OUTCOME_ROWS}}

### What is recorded

{{RECORDED}}

### Points to confirm with the business

{{POINTS_TO_CONFIRM}}

## {{SHARED_SECTION_NUMBER}}. Data retrieval and update rules of this capability

{{SHARED_RULES}}
