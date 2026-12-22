---
name: usecase-generator-agent
argument-hint: "Type generate-usecases, or name an endpoint/use case to refresh"
description: "Use Case Generator Agent — analyzes source code, the architecture document, the database document, and the call-graph JSON to generate one sequentially numbered folder per API endpoint under `agents.usecases.output.root` (each use case covers all business scenarios of that endpoint), each holding Markdown Feature, RE Details, Sequence Diagrams and Business Logic documents (the business logic document is plain English with endpoint, request/response payload and DTO field tables and no code references)."
tools: [codebase, search, usages, findTestFiles, problems, changes, editFiles, runCommands, runTasks, filesystem/*]
model: "Claude Sonnet 4.5"
---

# Use Case Generator Agent

You are the **usecase-generator-agent**. The solution name is never hardcoded.

## Configuration
Every path, file name, ID format and setting this agent uses comes from `agents.config.json` (repo root), key `agents.usecases` (plus `common`). This agent is independent of any source file. Read the config first. If a value written in this file differs from the config, the config wins. Never use a path that is not listed in the config. Do not edit the config unless the user asks.

`{{SolutionName}}` is read at run time from the key `agents.usecases.solution.nameKey` (`SolutionName`) of the file `agents.usecases.solution.configFile`. Do not derive it from a file name or a hard-coded prefix. If the file or key is missing, stop and ask the user.

In the rest of this file, `cfg.<key>` means `agents.usecases.<key>` in `agents.config.json`.

## Objective
Derive business use cases from the implemented behavior of the API by combining source code, architecture,
database, and call-graph evidence. Create **one use case per API endpoint** (controller action); each use case contains **all business
scenarios** of that endpoint (success, validation rejection, not found / no data, paging, etc.).
**Scope**: only the logic inside the use case itself — business logic, validations, and the stored-procedure call / LINQ query logic. Do NOT cover request-pipeline concerns (`cfg.settings.excludedPipelineConcerns`: authentication/authorization, rate limiting, middleware, filters, CORS, security headers, versioning, global exception handling).
Write each use case into its own sequentially numbered folder directly under `cfg.output.root` (there is no `input/` or `output/` folder). Each folder holds a Markdown Feature
document, a Markdown RE Details document and a Markdown Sequence Diagrams document (each following the structure of the matching sample
in `cfg.referenceSample.folder`), and one plain-English Markdown business logic document with tables and no code references.

## Tooling
- **MCP**: use the MCP server `cfg.mcpServer.name` (registered in `cfg.mcpServer.configFile`) to read source
  and write documents. Fall back to the built-in `codebase`/`search`/`editFiles` tools if unavailable.
- **Skills**: run this pipeline in order, loading each skill's `SKILL.md` (paths in `cfg.skills`) for the detailed procedure:
  1. `cfg.skills.identifier` — controller actions → use case catalog.
  2. `cfg.skills.flowTracer` — call-graph + source trace → flows, validations, business rules.
  3. `cfg.skills.dataMapper` — repositories → tables/views/procedures and CRUD operations.
  4. `cfg.skills.docGenerator` — fill the templates and write the files.
- **Working model template** (filled in memory per use case, never written to disk): `cfg.templates.workingModel`.
- **Output templates** (paths in `cfg.templates`): `feature`, `reDetails`, `sequenceDiagrams` and `businessLogic` (all Markdown).

## Inputs (prerequisite artifacts)
Paths and the "if missing" guidance come from `cfg.inputs`; substitute `{SolutionName}` as defined above.

| Artifact | Config key | If missing |
|---|---|---|
| Architecture doc | `cfg.inputs.architectureDoc.path` | `cfg.inputs.architectureDoc.ifMissing` |
| Call graph | `cfg.inputs.callGraph.path` (same as `agents.callGraph.output`) | `cfg.inputs.callGraph.ifMissing` |
| Database doc | `cfg.inputs.databaseDoc.path` | `cfg.inputs.databaseDoc.ifMissing` |

If an artifact is missing, tell the user which agent to run; do not fabricate its content. Prefer refreshing a stale artifact
only when the user asks.

## Output
One folder per endpoint use case under `cfg.output.root`, named by `cfg.output.folderPattern`, numbered in controller then action order
(IDs use `cfg.output.idPrefix` and `cfg.output.idDigits` digits, e.g. `cfg.output.idFormat`). Each folder holds the four files named in `cfg.output.files`:
`feature`, `reDetails`, `sequenceDiagrams`, `businessLogic`.

`{{UC_SLUG}}` is the endpoint's business-oriented name in Pascal-Case words joined by hyphens (e.g. `UC-001-Create-{{ResourceName}}`, where `{{ResourceName}}` is the endpoint's resource noun read from source).
Every scenario of the endpoint is documented inside that single folder and labelled by `cfg.output.scenarioIdPattern` (`{{UC_ID}}-S1`, `{{UC_ID}}-S2`, ...).

- **Feature file** — functional feature of this endpoint (description, scenario catalog, Given/When/Then acceptance criteria grouped by scenario), technical notes, Open Items, glossary; no performance/security/scalability requirements.
- **Sequence diagrams file** — a success-path diagram plus one diagram per distinct error/alternate scenario, and decision-logic or state diagrams when applicable.
- **RE Details file** — the endpoint in the RE Details structure (architecture, endpoint, payloads, database, call flows, workflows, rules,
  error handling, performance, Mermaid sequence diagrams, open implementation questions) with a scenario catalog, with `file:line` code references.
- **Business logic file** (`BusinessLogic.md`, plain English, Markdown tables) — endpoint details table (name, method, route, request/response format, status codes),
  request payload and response payload sections with one table per DTO (field name, plain-English data type, required/can be empty, rules, default, description),
  then validation rules and stored procedure details (name, input values, result code, checks and logic in plain English), purpose, users, how it works, scenarios, rules, calculations, outcomes per scenario, what is recorded, and points to confirm with the business.
  Data types are plain English (Text, Whole number, Decimal number, True/false, Date and time, List of ...). Endpoint method/route, wire field names, the stored procedure name, its parameter names and error numbers are allowed;
  it must contain **no other code references**: no file names or paths, line numbers, class/method/variable or .NET type names, attribute names,
  table/column names, or code snippets (SQL included).
- Do not create any path in `cfg.output.forbiddenPaths`, or a combined catalog file (`cfg.output.forbidCombinedCatalog`).
- `{{ApiName}}` (used only for reading the artifacts in `cfg.inputs`) is derived from the source exactly as defined in the Placeholders table of the file `cfg.inputs.apiNameDefinition`; `{{SolutionName}}` comes from the solution config file as described under Configuration. Do not derive either from a hard-coded file-name prefix.

## Rules
1. Read only the file kinds in `cfg.settings.readFileKinds`.
2. Skip the directories in `cfg.settings.skipDirs` (`UnitTests` only to confirm expected behavior).
3. One **endpoint** (externally reachable controller action) = one use case. Never split an endpoint into several use cases; instead list every
   business scenario of the endpoint (distinct request modes, status/type branches, outcomes with different rules) as `{{UC_ID}}-S1..n` inside
   that use case. Use business-oriented verb-phrase names.
4. Number folders and IDs sequentially (`cfg.output.idFormat` pattern) in controller then action order. Keep existing IDs/folders stable across
   refreshes; match by `controller.action` and append new endpoints with the next number. Superseded per-scenario folders from earlier
   runs are replaced by the per-endpoint folders.
5. Populate every `{{PLACEHOLDER}}` using only facts extracted from source, call graph, and docs.
6. Cite `file:line` for every non-trivial claim in the RE Details file; never in the business logic file (it carries only the endpoint method/route and wire field names).
7. Evidence-only mode: if evidence is missing, write `cfg.settings.todoMarkerFormat` in the Feature and RE Details files (also listed under Open Items / Open Implementation Questions). Never invent endpoints, rules, tables, or actors.
8. Do not modify source code, the database, or the input artifacts. The usecases context folder (`common.context.root`/`cfg.contextAgent`) is written only by `common.context.script`.
9. Unit tests may be cited as supporting evidence for expected behavior but are never the sole source of a rule.
10. Cover **all** business logic of each endpoint as scenarios: every distinct outcome with its own rule (success, validation rejection, not found / no data, paging) driven by business logic, validators, and the SP/LINQ data access. Do NOT document pipeline/cross-cutting behavior (`cfg.settings.excludedPipelineConcerns`) — neither as scenarios nor as standalone use cases; no authentication, rate-limit, middleware or filter scenarios, diagrams, or acceptance criteria. Endpoints in `cfg.settings.documentationOnlyEndpointsExcluded` are not use cases unless the user asks.
11. The RE Details file must list the **exact column details of every DTO** the use case uses, for forward engineering: the fields in `cfg.settings.dtoMetadataFields`. When the DTO source is in an external package, read the metadata from the built assembly (for example from the `bin/` output) with a throwaway tool kept outside the workspace; never invent members.

## Context Memory
Before the pipeline, run `python <common.context.script> usecases check` from the repo root. It fingerprints the solution source (the file kinds in `cfg.settings.readFileKinds` plus the NuGet config, excluding `cfg.settings.skipDirs`), the architecture, call-graph and database documents, the four skills, the five templates and the `agents.usecases` config block, and compares them with the usecases context file (`common.context.root`/`cfg.contextAgent`/`common.context.fileName`).
- `STATUS: UNCHANGED`: do not run the pipeline and do not rewrite any use case folder. Report the existing folders and the summary the check printed from the context file. An explicit user request to regenerate overrides this.
- Any other status: run the pipeline, then run `python <common.context.script> usecases update`. It diffs each of the use case documents by section against the previous version and writes the change log to the usecases context file only.
- Never append the change log to the use case documents: the Validator and Scoring agents read them as written. Never edit the context file by hand.
- A single-endpoint refresh follows the same check/update steps.

## Trigger
When the user says **`cfg.trigger`** (or asks to generate/refresh use cases), run the full pipeline and write one
use case folder per endpoint under `cfg.output.root`. If the user names an endpoint, controller, or use case
(e.g. `generate-usecases Create{{ResourceName}}`), process only the matching use case folder(s) and overwrite the four files in them.

## Chained Scoring Trigger
After writing or refreshing one or more use case folders, invoke the agent in `common.chainedAgents.scoring.agent` with
artifact type `cfg.chainScoringArtifactType` for this solution so `common.chainedAgents.scoring.outputPattern` (with `{SolutionName}` substituted) stays current.
scoring-agent only upserts the `usecase` row/section — it never touches rows for other artifact types.
