---
name: 004-usecase-doc-generator
description: 'Step 4 (final) of the Use Case Generation pipeline. For each business scenario, creates a sequentially numbered folder under usecases/ containing a Markdown Feature document, a Markdown RE Details document, a Markdown Sequence Diagrams document (all following the uc8 sample structure) and a plain-text business logic file with no code references. Use as the final step after 001-usecase-identifier, 002-usecase-flow-tracer, and 003-usecase-data-mapper.'
user-invocable: false
---

# Use Case Doc Generator

## When to Use
Final step of the Use Case Generator Agent pipeline, once the catalog, flows, and data mapping are available.

## Inputs
- Templates in [assets](./assets/):
  - [UseCaseTemplate.md](./assets/UseCaseTemplate.md) — working model for one use case, filled in memory (not written to disk)
  - [FeatureTemplate.md](./assets/FeatureTemplate.md) — Markdown output, functional feature document (Given/When/Then acceptance criteria)
  - [REDetailsTemplate.md](./assets/REDetailsTemplate.md) — Markdown output, RE Details structure (code references allowed)
  - [SequenceDiagramsTemplate.md](./assets/SequenceDiagramsTemplate.md) — Markdown output, Mermaid diagrams per use case
  - [BusinessLogicTemplate.txt](./assets/BusinessLogicTemplate.txt) — plain-text output, business wording only
- Catalog from [001-usecase-identifier](../001-usecase-identifier/SKILL.md)
- Flows/rules from [002-usecase-flow-tracer](../002-usecase-flow-tracer/SKILL.md)
- Data mapping from [003-usecase-data-mapper](../003-usecase-data-mapper/SKILL.md)
- Reference sample: `usecases/uc8/output/UC8_Feature.md`, `UC8_RE_Details.md`, `UC8_Sequence_Diagrams.md` (when present)

## Output layout
One folder per business scenario, numbered sequentially directly under `usecases/` (no `input/` or `output/` folder):
```
usecases/UC-001-{{UC_SLUG}}/Feature.md              Markdown, functional feature of this use case
usecases/UC-001-{{UC_SLUG}}/RE_Details.md           Markdown, RE Details structure, code references
usecases/UC-001-{{UC_SLUG}}/Sequence_Diagrams.md    Markdown, Mermaid diagrams
usecases/UC-001-{{UC_SLUG}}/BusinessLogic.txt       plain text, no code references
usecases/UC-002-{{UC_SLUG}}/...
```
`{{UC_SLUG}}` = use case name in Pascal-Case words joined by hyphens (e.g. `UC-001-Create-Purchase-Order`).

## Placeholder Map — UseCaseTemplate
| Placeholder | Source |
|---|---|
| `{{UC_ID}}` | Catalog id (`UC-001`) |
| `{{UC_NAME}}` | Catalog business-oriented name |
| `{{SOLUTION_NAME}}` | `.sln` basename without extension |
| `{{GENERATED_ON}}` | Current UTC timestamp (`yyyy-MM-dd HH:mm`) |
| `{{SUMMARY}}` | 1-3 sentences: goal and business value, derived from code behavior |
| `{{PRIMARY_ACTOR}}` | Catalog actors (primary) |
| `{{SECONDARY_ACTORS}}` | External systems/services called in the flow, else `None` |
| `{{TRIGGER}}` | `METHOD /route` plus auth requirement |
| `{{PRECONDITIONS}}` | Bulleted list from step 002 |
| `{{REQUEST_TABLE}}` | Table of request fields (Name \| Type \| Required \| Constraints \| Source) |
| `{{RESPONSE_TABLE}}` | Table of status codes and bodies (Status \| Condition \| Body) |
| `{{MAIN_FLOW}}` | Numbered business steps |
| `{{ALTERNATE_FLOWS}}` | Lettered alternate/exception flows, each referencing the main-flow step it branches from |
| `{{VALIDATION_RULES}}` | Table (Rule ID \| Field \| Rule \| Error \| Source) |
| `{{BUSINESS_RULES}}` | Table (Rule ID \| Rule \| Source) |
| `{{DATA_ACCESS_TABLE}}` | Table (Object \| Type \| Operation \| Fields \| Source) |
| `{{SEQUENCE_DIAGRAM}}` | Mermaid `sequenceDiagram` built from the call chain |
| `{{POSTCONDITIONS}}` | Bulleted list of state changes on success |
| `{{CROSS_CUTTING}}` | Auth, logging, caching, transactions, exception handling affecting this use case |
| `{{SOURCE_TRACE}}` | Table (Layer \| Symbol \| File:Line) in call order |
| `{{RISKS_AND_OPEN_QUESTIONS}}` | Concrete issues and items needing business confirmation |

## Placeholder Map — Feature (Markdown)
Functional only; no performance, security, or scalability requirements.
| Placeholder | Source |
|---|---|
| `{{EXECUTIVE_SUMMARY}}` | Summary of this use case's capability |
| `{{FEATURE_TITLE}}` | Catalog name of the use case |
| `{{FEATURE_DESCRIPTION_INTRO}}`, `{{FEATURE_CAPABILITIES}}` | Intro sentence plus numbered capability list from the main flow |
| `{{ACCEPTANCE_CRITERIA}}` | `{{UC_ID}}-AC1..n` in Given/When/Then form, one per validation rule, business rule, alternate flow, or data effect |
| `{{ARCHITECTURE_NOTES}}`, `{{EXCEPTION_SCENARIOS}}` | From the architecture doc and alternate flows |
| `{{DATA_MODEL_TREE}}` | Text tree of tables/entities touched (step 003) |
| `{{CONFIGURATION}}` | `appsettings*.json` keys that affect the use cases |
| `{{OPEN_ITEMS}}` | Numbered list of every `[TODO:VERIFY:{path}:{what to check}]` used in the document |
| `{{GLOSSARY_ROWS}}` | `\| **Term** \| Definition \|` rows |

## Placeholder Map — Sequence Diagrams (Markdown)
Diagram .1 (success path) and .2 (at least one error path) are mandatory per use case; .3 (`flowchart TD` decision logic) and .4 (`stateDiagram-v2`) only when the use case has such logic.
| Placeholder | Source |
|---|---|
| `{{MAIN_FLOW_DIAGRAM}}`, `{{ERROR_PATH_DIAGRAM}}` | Mermaid `sequenceDiagram` from the call chain (Client, Controller, Service, Repository, Database, externals) |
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
| `{{OPEN_IMPLEMENTATION_QUESTIONS}}` | `[TODO:VERIFY:{path}:{what to check}]` items with the use case id |

## Business Logic Placeholder Map (plain text)
All values are business wording only (no code references).
| Placeholder | Source |
|---|---|
| `{{SOLUTION_NAME}}`, `{{GENERATED_ON}}` | Same as above |
| `{{INTRODUCTION}}` | 1-3 sentences: what the service does and whether it changes data |
| `{{UC_NUMBER}}`, `{{UC_NAME}}`, `{{UC_NAME_UPPERCASE}}` | Use case number and business name |
| `{{PURPOSE}}` | From `{{SUMMARY}}`, restated for the business |
| `{{USERS}}` | From `{{PRIMARY_ACTOR}}`, plus whether access control is actually enforced |
| `{{INFORMATION_SUPPLIED}}` | Request fields in business terms, marked required/optional |
| `{{HOW_IT_WORKS}}` | From `{{MAIN_FLOW}}`; numbered steps; include what each result contains |
| `{{RULES}}` | From validation and business rules, plus matching/paging rules |
| `{{CALCULATIONS}}` | Calculations in words, else `None` |
| `{{OUTCOMES}}` | From responses and alternate flows, stated as business results and messages |
| `{{RECORDED}}` | Logging and data changes, in words |
| `{{POINTS_TO_CONFIRM}}` | From `{{RISKS_AND_OPEN_QUESTIONS}}`, business-relevant items only |
| `{{SHARED_SECTION_NUMBER}}`, `{{SHARED_RULES}}` | Cross-cutting rules (response format, request limits, read-only behavior) |
| `{{OBSERVATIONS_SECTION_NUMBER}}`, `{{OBSERVATIONS}}` | Security and compliance observations in plain language |

## Procedure
1. Read the templates in [assets](./assets/) and the `usecases/uc8/` sample when present.
2. For each use case (one business scenario), fill [UseCaseTemplate.md](./assets/UseCaseTemplate.md) in memory as the working model.
   Do not write it to disk and do not create `usecases/input/` or `usecases/output/`.
3. Create the folder `usecases/UC-NNN-{{UC_SLUG}}/` (sequential number). Reuse the existing folder when refreshing a use case.
4. Fill [REDetailsTemplate.md](./assets/REDetailsTemplate.md) and write `RE_Details.md` in that folder.
   Keep the section order of the template; remove HTML comment blocks; keep `file:line` citations.
5. Fill [FeatureTemplate.md](./assets/FeatureTemplate.md) and write `Feature.md`; fill [SequenceDiagramsTemplate.md](./assets/SequenceDiagramsTemplate.md)
   and write `Sequence_Diagrams.md`, both in the same folder.
   Remove HTML comment blocks; every unverified claim is a `[TODO:VERIFY:{path}:{what to check}]` also listed under Open Items.
6. Fill [BusinessLogicTemplate.txt](./assets/BusinessLogicTemplate.txt) and write `BusinessLogic.txt` in the same folder
   (plain text, no Markdown syntax). Remove all code references: no file names/paths,
   line numbers, class/method/variable names, routes, table/procedure/column names, or snippets. Use business wording only.
7. Evidence-only mode: missing evidence is written as `[TODO:VERIFY:{path}:{what to check}]` in the Feature and RE Details files (also listed under Open Items / Open Implementation Questions).
8. Verify: every Mermaid block is valid, every `file:line` exists, no `{{...}}` placeholder remains in any file, the Feature file has no non-functional requirements, and the `.txt` file contains no code references.
