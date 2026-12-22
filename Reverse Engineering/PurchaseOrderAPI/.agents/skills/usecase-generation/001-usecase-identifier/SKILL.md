---
name: 001-usecase-identifier
description: 'Step 1 of the Use Case Generation pipeline. Identifies candidate use cases from the API surface (controller actions) and reads the existing architecture document to map each one to its layers. Use when starting or refreshing the usecases/ folder.'
user-invocable: false
---

# Use Case Identifier

## When to Use
First step of the Use Case Generator Agent pipeline. Produces the use case catalog that every later step enriches.

## Inputs
- Architecture document: `docs/{{APIName}}-Architecture.md` (if missing, run the `analyze-architecture` flow first or fall back to reading source directly).
- Controllers under `src/**/Controllers/` (`*.cs`).
- Optional user filter: a single endpoint, controller, or use case name.

## Procedure
1. Read `docs/{{APIName}}-Architecture.md` sections *Public API Surface* and *Domain Model*.
2. For each controller action (`[HttpGet/Post/Put/Delete/Patch]`), read the source and record:
   `{ controller, action, httpMethod, route, requestType, responseType, authAttributes, file, line }`.
3. Treat **one business scenario = one use case**. Start from each externally reachable action; split an action into several use cases
   when it supports clearly different business scenarios (distinct request modes, status/type branches, or outcomes with different rules).
   Merge actions only when they are clearly one business goal (e.g. a create + confirm pair), and say so in the catalog.
4. Name each use case as a verb phrase from the business perspective (e.g. `Create Purchase Order`, not `POST /api/po`).
5. Assign sequential IDs `UC-001`, `UC-002`, ... ordered by controller then action order in source. Each ID maps to one folder
   `usecases/UC-NNN-{{UC_SLUG}}/`. Keep existing IDs stable when refreshing — match by `controller.action` + scenario, append new ones at the end.
6. Identify the **primary actor** from auth attributes/roles/policies (`Not determined from source` if absent) and any
   **secondary actors** (external systems called from the flow).
7. Add use cases for every distinct outcome with its own rule (success, validation rejection, not found / no data, paging, authentication failure)
   and for pipeline behavior in `Program.cs` / `ProgramExtensions.cs` (authentication, rate limiting, CORS/security headers/HSTS, API versioning, Swagger).

## Output
Use case catalog: list of `{ id, name, controller, action, httpMethod, route, actors, authAttributes, file, line }`
passed to [002-usecase-flow-tracer](../002-usecase-flow-tracer/SKILL.md).

## Rules
- Only include actions found in source; never invent endpoints.
- Skip infrastructure-only endpoints (health checks, swagger) unless the user asks for them. Authentication/token endpoints
  are included as use cases.
