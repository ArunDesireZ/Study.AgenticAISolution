---
name: 001-usecase-identifier
description: 'Step 1 of the Use Case Generation pipeline. Identifies candidate use cases from the API surface (controller actions) and reads the existing architecture document to map each one to its layers. Use when starting or refreshing the use case output folder (agents.usecases.output.root).'
user-invocable: false
---

# Use Case Identifier

## When to Use
First step of the Use Case Generator Agent pipeline. Produces the use case catalog that every later step enriches.

## Inputs
Paths come from `agents.config.json` key `agents.usecases` (`cfg`); `{{SolutionName}}` is read from `cfg.solution.configFile` (`cfg.solution.nameKey`).
- Architecture document: `cfg.inputs.architectureDoc.path` (if missing, run the `analyze-architecture` flow first or fall back to reading source directly).
- Controllers under `agents.usecases.settings.controllersGlob` (`*.cs`).
- Optional user filter: a single endpoint, controller, or use case name.

## Procedure
0. Context check: run `python <common.context.script> usecases check`. If it prints `STATUS: UNCHANGED`, stop the whole pipeline and reuse the existing use case folders (see "Context Memory" in the usecase generator agent file, `agents.usecases.agent.file`); an explicit user request to regenerate overrides this.
1. Read the architecture document (`cfg.inputs.architectureDoc.path`) sections *Public API Surface* and *Domain Model*.
2. For each controller action (`[HttpGet/Post/Put/Delete/Patch]`), read the source and record:
   `{ controller, action, httpMethod, route, requestType, responseType, authAttributes, file, line }`.
3. Treat **one endpoint (controller action) = one use case**. Never split an endpoint into several use cases. Merge actions only when they
   are clearly one business goal (e.g. a create + confirm pair), and say so in the catalog.
4. Name each use case as a verb phrase from the business perspective (e.g. `Create {{ResourceName}}`, not `{{HttpMethod}} {{Route}}`). `{{ResourceName}}` is the business noun of the controller/route being processed, read from source.
5. Assign sequential IDs `UC-001`, `UC-002`, ... ordered by controller then action order in source. Each ID maps to one folder
   `cfg.output.folderPattern` under `cfg.output.root`. Keep existing IDs stable when refreshing — match by `controller.action`, append new endpoints at the end.
6. Identify the **primary actor** from auth attributes/roles/policies (`Not determined from source` if absent) and any
   **secondary actors** (external systems called from the flow).
7. For each use case, list its **business scenarios** (`{{UC_ID}}-S1..n`): the success path (and each distinct request mode/status/type branch),
   every distinct outcome with its own rule (validation rejection, not found / no data, paging) driven by business logic, validators and SP/LINQ data access.
   Do NOT include request-pipeline behavior (`cfg.settings.excludedPipelineConcerns`: authentication/authorization, rate limiting, CORS/security headers,
   API versioning, middleware, filters, global exception handling) as scenarios or use cases.

## Output
Use case catalog: list of `{ id, name, controller, action, httpMethod, route, actors, authAttributes, file, line, scenarios: [{ id, name, kind, trigger, outcome }] }`
passed to `002-usecase-flow-tracer` (`agents.usecases.skills.flowTracer`).

## Rules
- Only include actions found in source; never invent endpoints.
- Skip infrastructure-only endpoints (health checks, swagger/OpenAPI documentation) unless the user asks for them. Authentication/token endpoints
  are included only for their own business logic and validations, not for pipeline concerns.
