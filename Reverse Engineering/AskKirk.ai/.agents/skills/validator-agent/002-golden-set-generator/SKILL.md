---
name: 002-golden-set-generator
description: 'Generates one Golden Set Rule document (.docx) per endpoint in the Golden Set folder (common.paths.goldenSetDir), in the Given/When/Then structure of Batch_Import_Golden_Business_Rules.docx, grounded in the code of all projects. Use for Phase 1 of the validator-agent after endpoint discovery.'
user-invocable: true
---

# Golden Set Generator

## When to Use
After `001-endpoint-discovery` (`agents.validator.skills.endpointDiscovery`) has produced the endpoint inventory.

## Prerequisites
- Python 3 with `python-docx` (`pip install -r <agents.validator.pythonRequirements>`).
- Tool: `agents.validator.script`, subcommand `rules`.
- Template: `agents.validator.template`, a copy of the Batch Import document; its structure and styles are the format to follow.
- Schema: [rules-json-schema.md](./references/rules-json-schema.md). Rule categories: [rule-categories.md](./references/rule-categories.md).

## Procedure
For each endpoint in the inventory:
1. Read every file on the call chain again if needed; collect facts per rule category.
2. Write the file named by `agents.validator.goldenSet.rulesFilePattern` following the schema. The document must hold the complete end-to-end business logic of the endpoint, in these parts:
   - `flow`: every step in execution order, from the controller to the data store and back, each with its layer, `where` (File.cs, Method) and what happens, including every check, branch, log call and the stored procedure steps.
   - `business_rules`: every condition, default, limit, formula, ordering, field list, log entry and failure rule that decides the result, with where it is defined. Each row has an id `AC-01`, `AC-02`, ... (the ids are what the Validation Report rates).
   - `outcomes`: one row per condition the caller can meet (status, response message, logging), including pipeline outcomes (400 validation, 500, 429, 401). Ids continue the `AC-xx` sequence.
   - `stored_procedures`: for each stored procedure the endpoint calls: purpose, parameters, the logic step by step, tables read (with join type and use), what it returns (columns), and the errors and codes. The tool copies the procedure definition word for word from the database document into the same section, so the name must match the `CREATE PROCEDURE` line there.
   - `external_facts`: facts read from external packages (step 7 of skill 001), each with package, version and date.
   - `cross_cutting`: rows for behavior that applies to every request: authentication, required headers, rate limiting, CORS, security headers, route and versioning. Each row has an id (the `AC-xx` sequence continues), a name, the logic as short statements (one per line starting with `- `) and where it is defined.
   - `dependencies`: everything the flow relies on outside its own business logic, one row per item with an id (the `AC-xx` sequence continues after `cross_cutting`), a `type` (`Data store`, `External service`, `Configuration setting`, `Feature flag` or `Shared package`), a name, how the flow uses it (including what happens when it is missing, empty or unreachable, and the shipped values from `appsettings*.json` and the project file; never copy passwords, secrets or keys into the row) and where it is defined. Cover the database and each stored procedure, every external service call, every setting the code reads, every compilation symbol or flag that changes behavior, and the shared packages that supply behavior. Look in `Program.cs`, `ProgramExtensions.cs`, the `DependencyInjection.cs` files, the `.csproj` files and `appsettings*.json`.
   - Do not write Given/When/Then anywhere in the document: business logic lives in the flow, the business rule rows, the outcomes and the stored procedure section, and the summary is plain prose.
3. In each row, `source` (and each flow step's `where`) names the code it came from as `File.cs, Method` (for example `{{ControllerFile}}.cs, {{ActionName}}`). The tool checks that every `.cs` file named in `flow`, `business_rules`, `outcomes`, `cross_cutting` and `dependencies` exists under `agents.validator.inputs.sourceRoot`.
4. Add `endpoint.keywords`: the business words a user story would use for this endpoint (resource names, field names, actions, status words). Phase 2 uses these to find the endpoint.
5. Completeness check before building: walk the code path once more and confirm that every branch, default, limit, log call and returned status appears in `flow`, `business_rules` or `outcomes`, and that every `(Confirm)` is something neither the code nor the external assemblies settle.
6. Build the document and update the index:
   ```powershell
   python <agents.validator.script> rules "<agents.validator.goldenSet.sourceDir>\<file>.rules.json"
   ```
7. Confirm console lines `Rules written : N`, `Output written to:` and `Index updated`. Output is `agents.validator.goldenSet.documentPattern`; the index is `agents.validator.goldenSet.indexFile`.
8. Verify with `python <agents.validator.script> read "<output.docx>"`: title, the flow, business rules, outcome and database logic sections, every id, examples and open items are present.
9. When every endpoint is built and verified, run `python <common.context.script> validator-golden-set update`. It diffs the rules JSON and the index against the previous run and rewrites the validator-golden-set context file. The change log is never appended to the `.docx`, the index or the rules JSON. Do not edit the context file by hand.

## Rules
- Ground every rule in code read in this run. Do not copy a rule, basis or fact from earlier context or from a rules JSON written before the Fresh Start (the reset removed them). Where code is silent or points to an external system, write an open item and mark the statement `(Confirm)`; never invent limits, validations or messages.
- Rules describe expected behavior of the endpoint in "shall" wording; each `then` bullet is one verifiable statement a user story can be checked against.
- Include status codes, error keys/messages from the error-key or constants classes found in code, and data sources exactly as in code.
- Never copy a secret (passwords, client secrets, signing keys, tokens) into a rules JSON or a document; say that the setting exists and where it is set.
- Never hand-edit the `.docx` or `endpoint-index.json`; edit the rules JSON and re-run.
- Re-running overwrites the document of the same endpoint and replaces its index entry.
- Do not modify source code.
