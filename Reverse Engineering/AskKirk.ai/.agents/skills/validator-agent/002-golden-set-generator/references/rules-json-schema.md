# Rules JSON Schema (Golden Set, one file per endpoint)

Path: `agents.validator.goldenSet.rulesFilePattern`, UTF-8. Consumed by `agents.validator.script rules`.

| Key | Type | Required | Notes |
|---|---|---|---|
| `title` | string | yes | For example `{{HttpMethod}} {{FullRoute}}\nGolden Set Rules` (`\n` = second title line) |
| `subtitle` | string | yes | Service | Controller | Version |
| `feature` | string | yes | What the endpoint does, in business terms |
| `intro` | string | yes | Scope, code projects analyzed, meaning of "Confirm" |
| `endpoint` | object | yes | See below |
| `flow` | array | yes | End-to-end steps in execution order: `{ layer, where, logic }` (`where` names `File.cs, Method` or the stored procedure) |
| `business_rules` | array | yes | Conditions, defaults, limits, formulas, field lists, log entries: `{ id, name, logic, source }`; `id` is `AC-01`... |
| `outcomes` | array | yes | One row per caller-visible condition: `{ id, condition, status, response, notes }` (`notes` optional); ids continue the `AC-xx` sequence |
| `stored_procedures` | array | no | `{ name, purpose, parameters: [{ name, type, default, meaning }], logic: [steps], tables: [{ table, use }], returns: [text], errors: [{ code, condition, effect }] }`; `name` must match a `CREATE PROCEDURE [dbo].[name]` in the database document, which the tool copies word for word |
| `external_facts` | array | no | Facts read from external packages: `{ item, fact, source }` (source = package, version, date observed) |
| `cross_cutting` | array | yes | Behavior that applies to every request: `{ id, name, logic, source }` (authentication, required headers, rate limiting, CORS, security headers, route and versioning); ids continue the `AC-xx` sequence; write `logic` as short statements, one per line starting with `- ` |
| `dependencies` | array | yes | What the flow relies on: `{ id, type, name, usage, source }`; `type` is one of `Data store`, `External service`, `Configuration setting`, `Feature flag`, `Shared package`; ids continue the `AC-xx` sequence after `cross_cutting`; no passwords, secrets or keys in `usage` |
| `examples` | object | no | `headers` (array), `rows` (array of arrays, same length as headers) |
| `summary` | string | no | Short prose summary of the endpoint's results; no Given/When/Then wording |
| `open_items_intro` | string | no | Lead-in sentence |
| `open_items` | array of strings | no | Facts the code does not settle |
| `source` | string | yes | Files analyzed, for example `{{ControllerFile}}.cs; {{RepositoryFile}}.cs` |

## endpoint object (all required)
`method` (`GET`), `route` (full route as callers use it, with `{param}` placeholders), `controller`, `action`, `keywords` (array of strings).

A Golden Set document has no Given/When/Then section. The business logic is described by the flow, the business rule rows, the outcome rows and the stored procedure section; behavior that applies to every request is described by the cross-cutting rows.

The tool fails with a clear message for any missing key, empty list, duplicate id, a stored procedure that is not in the database document, or a `.cs` file named in `flow`, `business_rules`, `outcomes`, `cross_cutting` or `dependencies` that does not exist under `agents.validator.inputs.sourceRoot`, or a dependency `type` outside the list.
