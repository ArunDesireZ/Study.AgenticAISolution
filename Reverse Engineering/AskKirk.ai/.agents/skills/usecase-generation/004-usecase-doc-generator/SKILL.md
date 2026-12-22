---
name: 004-usecase-doc-generator
description: 'Step 4 (final) of the Use Case Generation pipeline. For each endpoint use case (covering all of its business scenarios), creates a sequentially numbered folder under the use case output root (agents.usecases.output.root) containing a Markdown Feature document, a Markdown RE Details document, a Markdown Sequence Diagrams document (all following the structure of the templates) and a plain-English Markdown business logic document (tables for endpoint, request/response payload and DTO fields; no code references). Use as the final step after 001-usecase-identifier, 002-usecase-flow-tracer, and 003-usecase-data-mapper.'
user-invocable: false
---

# Use Case Doc Generator

## When to Use
Final step of the Use Case Generator Agent pipeline, once the catalog, flows, and data mapping are available.

## Inputs
Paths, file names and ID format come from `agents.config.json` key `agents.usecases` (`cfg`); the literal values shown below are the current defaults and `cfg` wins on any difference. `{{SolutionName}}` is read from `cfg.solution.configFile` (`cfg.solution.nameKey`).
- Templates in [assets](./assets/):
  - [UseCaseTemplate.md](./assets/UseCaseTemplate.md) — working model for one use case, filled in memory (not written to disk)
  - [FeatureTemplate.md](./assets/FeatureTemplate.md) — Markdown output, functional feature document (Given/When/Then acceptance criteria)
  - [REDetailsTemplate.md](./assets/REDetailsTemplate.md) — Markdown output, RE Details structure (code references allowed)
  - [SequenceDiagramsTemplate.md](./assets/SequenceDiagramsTemplate.md) — Markdown output, Mermaid diagrams per use case
  - [BusinessLogicTemplate.md](./assets/BusinessLogicTemplate.md) — Markdown output, plain English with tables, no code references
- Catalog from `001-usecase-identifier`
- Flows/rules from `002-usecase-flow-tracer`
- Data mapping from `003-usecase-data-mapper`
- Reference sample: `cfg.referenceSample.folder` / `cfg.referenceSample.files` (when present)

## Output layout
One folder per endpoint use case (all its scenarios inside), numbered sequentially directly under the use case output root (`agents.usecases.output.root`; no `input/` or `output/` folder):
```
<output root>/UC-001-{{UC_SLUG}}/Feature.md          Markdown, functional feature of this use case
<output root>/UC-001-{{UC_SLUG}}/RE_Details.md       Markdown, RE Details structure, code references
<output root>/UC-001-{{UC_SLUG}}/Sequence_Diagrams.md    Markdown, Mermaid diagrams
<output root>/UC-001-{{UC_SLUG}}/BusinessLogic.md    Markdown, plain English, tables, no code references
<output root>/UC-002-{{UC_SLUG}}/...
```
`{{UC_SLUG}}` = use case name in Pascal-Case words joined by hyphens (e.g. `UC-001-Create-{{ResourceName}}`, where `{{ResourceName}}` is the endpoint's resource noun read from source, in hyphenated Pascal-Case words).

## Scenario handling
A use case is one endpoint; its scenarios are `{{UC_ID}}-S1..n` (S1 = main success flow). In every document, group content per scenario:
Feature acceptance criteria as `{{UC_ID}}-S{{N}}-AC{{M}}`, a scenario catalog table (ID | Scenario | Trigger | Outcome/Status) in Feature and RE Details,
one Mermaid diagram per scenario with a distinct path in `Sequence_Diagrams.md`, and one row per scenario in the Scenarios and Outcomes tables of `BusinessLogic.md`.
Validation rules and business rules keep use-case-wide IDs (`BR-n`) with a `Scenario` column pointing to the scenario(s) they govern.

## Placeholder Map — UseCaseTemplate
| Placeholder | Source |
|---|---|
| `{{UC_ID}}` | Catalog id (`UC-001`) |
| `{{UC_NAME}}` | Catalog business-oriented name |
| `{{SOLUTION_NAME}}` | `.sln` basename without extension |
| `{{GENERATED_ON}}` | Current UTC timestamp (`yyyy-MM-dd HH:mm`) |
| `{{SUMMARY}}` | 1-3 sentences: goal and business value, derived from code behavior |
| `{{SCENARIO_CATALOG}}` | Table (Scenario ID \| Scenario \| Trigger/Condition \| Outcome/Status) listing every scenario of the endpoint |
| `{{PRIMARY_ACTOR}}` | Catalog actors (primary) |
| `{{SECONDARY_ACTORS}}` | External systems/services called in the flow, else `None` |
| `{{TRIGGER}}` | `METHOD /route` only (no auth requirement) |
| `{{PRECONDITIONS}}` | Bulleted list from step 002 |
| `{{REQUEST_TABLE}}` | Table of request fields (Name \| Type \| Required \| Constraints \| Source) |
| `{{RESPONSE_TABLE}}` | Table of status codes and bodies (Status \| Condition \| Body) |
| `{{MAIN_FLOW}}` | Numbered business steps (scenario S1) |
| `{{ALTERNATE_FLOWS}}` | One entry per remaining scenario (S2..n), each referencing the main-flow step it branches from |
| `{{VALIDATION_RULES}}` | Table (Rule ID \| Scenario \| Field \| Rule \| Error \| Source) |
| `{{BUSINESS_RULES}}` | Table (Rule ID \| Scenario \| Rule \| Source) |
| `{{DATA_ACCESS_TABLE}}` | Table (Object \| Type \| Operation \| Fields \| Source) |
| `{{SEQUENCE_DIAGRAM}}` | Mermaid `sequenceDiagram` built from the call chain |
| `{{POSTCONDITIONS}}` | Bulleted list of state changes on success |
| `{{CROSS_CUTTING}}` | Stored-procedure call / LINQ query logic of this use case: procedure or query, parameters, filters, joins, sorting, paging, result mapping, transactions. Exclude pipeline concerns (auth, rate limiting, middleware, filters, CORS, headers, versioning, global exception handling) |
| `{{SOURCE_TRACE}}` | Table (Layer \| Symbol \| File:Line) in call order |
| `{{RISKS_AND_OPEN_QUESTIONS}}` | Concrete issues and items needing business confirmation |

## Placeholder Map — Feature (Markdown)
Functional only; no performance, security, or scalability requirements.
| Placeholder | Source |
|---|---|
| `{{EXECUTIVE_SUMMARY}}` | Summary of this use case's capability |
| `{{FEATURE_TITLE}}` | Catalog name of the use case |
| `{{FEATURE_DESCRIPTION_INTRO}}`, `{{FEATURE_CAPABILITIES}}` | Intro sentence plus numbered capability list from the main flow |
| `{{SCENARIO_CATALOG}}` | Same table as the working model |
| `{{ACCEPTANCE_CRITERIA}}` | Grouped by scenario (`#### {{UC_ID}}-S{{N}}: {{SCENARIO_NAME}}`), each `{{UC_ID}}-S{{N}}-AC{{M}}` in Given/When/Then form, one per validation rule, business rule, alternate flow, or data effect |
| `{{ARCHITECTURE_NOTES}}`, `{{EXCEPTION_SCENARIOS}}` | From the architecture doc and alternate flows |
| `{{DATA_MODEL_TREE}}` | Text tree of tables/entities touched (step 003) |
| `{{CONFIGURATION}}` | `appsettings*.json` keys that affect the use cases |
| `{{OPEN_ITEMS}}` | Numbered plain list (no `[TODO:VERIFY` syntax) of every unresolved question; inline markers in the document are not repeated as markers |
| `{{GLOSSARY_ROWS}}` | `\| **Term** \| Definition \|` rows |

## Placeholder Map — Sequence Diagrams (Markdown)
Diagram .1 (success path) is mandatory; add one further `sequenceDiagram` per scenario with a distinct path (.2, .3, ... — at least one error path); a final `flowchart TD` decision-logic diagram and `stateDiagram-v2` only when the use case has such logic.
| Placeholder | Source |
|---|---|
| `{{MAIN_FLOW_DIAGRAM}}`, `{{SCENARIO_DIAGRAMS}}` | Mermaid `sequenceDiagram` from the call chain (Client, Controller, Service, Repository, Database, externals), one per scenario path |
| `{{DECISION_FLOWCHART}}`, `{{STATE_DIAGRAM}}` | Optional diagrams from stored-procedure/service decision logic and state changes |

## Placeholder Map — RE Details (Markdown)
Built from the same facts as the working model, reorganized by RE section. The document covers one use case; prefix its headings with the UC id.
| Placeholder | Source |
|---|---|
| `{{SERVICE_ARCHITECTURE_TREE}}`, `{{KEY_COMPONENTS_ROWS}}` | Layers, classes, files in the call chain |
| Endpoint block (`{{ENDPOINT_NAME}}` ... `{{ENDPOINT_PROCESSING_FLOW}}`) | Controller action, request/response models, `file:line` |
| `{{PAYLOAD_SCHEMA_SECTIONS}}` | Request/response/DTO and stored-procedure parameter definitions |
| `{{DATABASE_SECTIONS}}` | Tables, columns, stored procedures from step 003 and the database doc |
| `{{CODE_CALL_FLOWS}}`, `{{PROCESSING_WORKFLOWS}}` | Step 002 call chain and main/alternate flows |
| `{{ELIGIBILITY_RULES}}` | Validation and business rules with citations |
| `{{ERROR_RESPONSE_FORMAT}}`, `{{ERROR_SCENARIO_ROWS}}`, `{{RETRY_AND_CIRCUIT_BREAKER}}`, `{{TIMEOUT_HANDLING}}` | Error-to-HTTP mapping, retry/timeout settings, else `Not determined from source` |
| `{{DB_QUERY_NOTES}}`, `{{API_RESPONSE_NOTES}}`, `{{SCALABILITY_NOTES}}` | Only evidenced observations |
| `{{SEQUENCE_DIAGRAMS}}` | Success-path and error-path Mermaid diagrams for the use case |
| `{{LOGIC_TRACE}}` | Line-numbered trace of the logic inside the use case only: business logic and validations (File:Line, Kind, Logic, Scenario), the stored-procedure hook (parameters, output parameter, result handling), stored-procedure internals from the database document, and LINQ usage. No pipeline concerns |
| `{{OPEN_IMPLEMENTATION_QUESTIONS}}` | Plain list items starting `**Open**` and naming the use case id (no `[TODO:VERIFY` syntax; inline markers are not repeated) |

## Business Logic Placeholder Map (Markdown, plain English, tables)
All values are business wording. Allowed technical wording: endpoint name, HTTP method, route, wire field names (exactly as sent/returned), plain-English data types, stored procedure name, its parameter names and error numbers. Everything else is code-free (see Procedure step 6). Use Markdown pipe tables (header + separator row, one row per line, no line breaks inside a cell) so the tables render when the file is previewed or converted.
| Placeholder | Source |
|---|---|
| `{{SOLUTION_NAME}}`, `{{GENERATED_ON}}`, `{{UC_ID}}` | Same as above |
| `{{INTRODUCTION}}` | 1-3 sentences: what the service does and whether it changes data |
| `{{UC_NUMBER}}`, `{{UC_NAME}}` | Use case number and business name |
| `{{ENDPOINT_NAME}}`, `{{HTTP_METHOD}}`, `{{ROUTE}}` | Endpoint display name, method and route from the controller action (step 001) |
| `{{ENDPOINT_SUMMARY}}` | One plain sentence on what the endpoint does |
| `{{REQUEST_FORMAT}}`, `{{RESPONSE_FORMAT}}` | How input is sent (form fields, query string, route value, JSON body) and how the answer is returned (JSON) |
| `{{CHANGES_DATA}}` | `Reads only` or what is created/changed, in words |
| `{{STATUS_CODE_ROWS}}` | Rows (Status \| Meaning \| When it is returned \| Message shown) from `{{RESPONSE_TABLE}}` and alternate flows |
| `{{REQUEST_INTRO}}` | One or two sentences on how the request is supplied, with a short example |
| `{{REQUEST_FIELD_ROWS}}` | One row per request field/parameter (Field name \| Data type \| Required \| Allowed values and rules \| Default \| Description) from the request DTO metadata (`cfg.settings.dtoMetadataFields`) |
| `{{ENVELOPE_FIELD_ROWS}}` | One row per member of the common answer envelope (Field name \| Data type \| Description) |
| `{{RESPONSE_INTRO}}`, `{{RESPONSE_DATA_TABLES}}` | One table per response DTO / group of fields (Field name \| Data type \| Can be empty \| Rules on the value \| Description), covering every property of every DTO nested in the answer |
| `{{PURPOSE}}` | From `{{SUMMARY}}`, restated for the business |
| `{{VALIDATION_INTRO}}`, `{{VALIDATION_ROWS}}` | One row per validation (Rule `V{{N}}` \| Scenario \| Applies to \| Check in plain English \| What happens when it fails), from `{{VALIDATION_RULES}}`: input binding, endpoint checks, service checks and stored-procedure checks, in the order they run; include defaults/limits that are corrected instead of rejected and the "no validation" facts that matter (for example no minimum length) |
| `{{STORED_PROCEDURE_INTRO}}` | From step 003: one sentence naming the procedure(s) the use case calls, or stating that no data store is used |
| `{{PROCEDURE_DATABASE}}` | Database engine, database name as stated in the database document and the schema-qualified procedure name; no server names, connection strings or credentials |
| `{{PROCEDURE_DATA_USED}}` | The kinds of records the procedure reads or changes, named in business words (no table or column names) |
| `{{PROCEDURE_NAME}}`, `{{PROCEDURE_SUMMARY}}`, `{{PROCEDURE_DATA_EFFECT}}`, `{{PROCEDURE_RETURNS}}` | Procedure name, one-sentence purpose, `Reads only` or what is changed, and what it returns, all in words (no table/column names, no SQL) |
| `{{PROCEDURE_INPUT_ROWS}}` | One row per procedure parameter (Parameter name \| plain-English type \| Required \| Default \| Description) |
| `{{PROCEDURE_OUTPUT_ROWS}}` | One row per output value and code (Parameter \| type \| Value \| Meaning) |
| `{{PROCEDURE_LOGIC_STEPS}}` | Numbered plain-English steps of the checks and logic inside the procedure (validations with their error numbers and messages, filters, joins in words, grouping, calculations, ordering, paging, error handling) |
| `{{PROCEDURE_RESULT_HANDLING}}` | How the service turns the procedure result into outcomes (empty result, non-zero code logging, which records are used) |
| `{{USERS}}` | From `{{PRIMARY_ACTOR}}` (no access-control discussion) |
| `{{HOW_IT_WORKS}}` | From `{{MAIN_FLOW}}`; numbered steps; include what each result contains |
| `{{SCENARIO_ROWS}}` | One row per scenario (`{{UC_ID}}-S{{N}}` \| name \| when it happens \| what the caller receives) |
| `{{RULES}}` | From validation and business rules, plus matching/paging rules |
| `{{CALCULATIONS}}` | Calculations in words, else `None` |
| `{{OUTCOME_ROWS}}` | One row per scenario outcome (Scenario \| Outcome \| Status \| Message), from responses and alternate flows |

Plain-English data types (map from the DTO metadata): `int`/`int?` -> Whole number; `short` -> Small whole number; `long` -> Large whole number; `decimal`/`double` -> Decimal number; `bool` -> True/false; `DateTime` -> Date and time; `DateTimeOffset` -> Date and time (with time zone offset); `string` -> Text (add `up to N characters` from the length rule); `List<T>` -> List of ...; nested DTO -> Group of fields. Required/can-be-empty come from nullability and required-validation; range and length rules are restated in words.
| `{{RECORDED}}` | Logging and data changes, in words |
| `{{POINTS_TO_CONFIRM}}` | From `{{RISKS_AND_OPEN_QUESTIONS}}`, business-relevant items only |
| `{{SHARED_SECTION_NUMBER}}`, `{{SHARED_RULES}}` | Data retrieval/update rules in business words (matching, filtering, sorting, paging, read-only vs. changes data); no pipeline concerns |

## Procedure
1. Read the templates in [assets](./assets/) and the optional reference sample (`agents.usecases.referenceSample`) when present.
2. For each use case (one endpoint, all its scenarios), fill [UseCaseTemplate.md](./assets/UseCaseTemplate.md) in memory as the working model.
   Do not write it to disk and do not create `input/` or `output/` folders under the output root.
3. Create the use case folder under the output root (`UC-NNN-{{UC_SLUG}}/`,sequential number). Reuse the existing folder when refreshing a use case.
   Remove superseded per-scenario folders from earlier runs only after the per-endpoint folders are written.
4. Fill [REDetailsTemplate.md](./assets/REDetailsTemplate.md) and write `RE_Details.md` in that folder.
   Keep the section order of the template; remove HTML comment blocks; keep `file:line` citations.
5. Fill [FeatureTemplate.md](./assets/FeatureTemplate.md) and write `Feature.md`; fill [SequenceDiagramsTemplate.md](./assets/SequenceDiagramsTemplate.md)
   and write `Sequence_Diagrams.md`, both in the same folder.
   Remove HTML comment blocks; every unverified claim is a `[TODO:VERIFY:{path}:{what to check}]` written once inline, and the same question is also listed under Open Items as plain text.
6. Fill [BusinessLogicTemplate.md](./assets/BusinessLogicTemplate.md) and write `BusinessLogic.md` in the same folder
   (Markdown tables, plain English; remove the template's HTML comments). Include the endpoint details, request payload and response payload
   tables with every DTO field and its plain-English data type, the validation rules table and the stored procedure details. Remove all other code references: no file names/paths,
   line numbers, class/method/variable or .NET type names, attribute names, table/column names, or snippets (SQL included). Method, route, wire field names, the stored procedure name, its parameter names and error numbers are the only technical wording allowed.
   When refreshing a folder that still holds an old `BusinessLogic.txt`, delete it after `BusinessLogic.md` is written.
7. Evidence-only mode: missing evidence is written as `[TODO:VERIFY:{path}:{what to check}]` inline in the Feature and RE Details files; Open Items / Open Implementation Questions list the same questions as plain text, not as markers.
8. Verify: every Mermaid block is valid, every `file:line` exists, no `{{...}}` placeholder remains in any file, the Feature file has no non-functional requirements, and `BusinessLogic.md` has the endpoint, request and response tables, lists every DTO field, and contains no code references.
9. Run `python <common.context.script> usecases update`. It diffs each document by section against the previous version and rewrites the usecases context file. The change log is never appended to the use case documents. Do not edit the context file by hand.
