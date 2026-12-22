---
name: 001-endpoint-discovery
description: 'Scans every project under the source root (common.paths.sourceRoot) to list all HTTP endpoints (controllers, minimal APIs) with method, route, controller, action, auth, versioning and the call chain through Application, Domain and Infrastructure. Use as the first step of Golden Set rule generation, or to refresh the endpoint inventory.'
user-invocable: true
---

# Endpoint Discovery

## When to Use
Phase 1 of the validator-agent, before any Golden Set rule is written. Also when controllers were added or changed.

## Context check (before the Fresh Start)
The validator-agent runs `python <common.context.script> validator-golden-set check` before it empties the Golden Set folder (`common.paths.goldenSetDir`) (see "Context Memory" in the validator agent file, `agents.validator.agent.file`). If it printed `STATUS: UNCHANGED`, this skill and 002 do not run: the existing Golden Set is reused. An explicit user request to regenerate overrides this.

## Fresh scan (first)
The Fresh Start of the validator-agent has run: earlier context is discarded and the Golden Set folder (`common.paths.goldenSetDir`) is empty. Build the inventory only from files you open in this run. Do not use an endpoint list, call chain or summary produced earlier or by another agent (usecase-generator, architecture or call-graph agents).

## Procedure
1. List every source file under `agents.validator.inputs.sourceRoot` excluding `bin/` and `obj/`, across all projects found there (whatever their names or number).
2. Find endpoints with the search tool:
   - Controllers: `[Http(Get|Post|Put|Delete|Patch)`, `[Route(`, `[ApiController]`, `[ApiVersion`, `[Authorize`, `[AllowAnonymous`.
   - Minimal APIs: `.Map(Get|Post|Put|Delete|Patch)(`.
   - Route constants: resolve every constant used in a route attribute (for example `{{RouteConstantClass}}.{{RouteConstantName}}`, both read from the source) to its literal value.
3. For each endpoint, build the full route (class route + action route + API version) and record: HTTP method, full route, controller, action, authorization, request parameters (route, query, header, body) and response types with status codes (`[ProducesResponseType]`, `Ok(`, `BadRequest(`, `NotFound(`, `StatusCode(`).
4. Trace each action completely, from the controller to the data store and back. Open every file on the path and record, in execution order: the attributes and model binding, every check and branch in the action, each service and repository method called, the stored procedure or query with its parameters, how each result becomes a response (status, message, error code), and every log call with its text. Do not guess from names, and do not stop at the first layer.
5. Record cross-cutting behavior that applies to the endpoint: filters (for example custom header filter), middleware order, authentication scheme, exception handling, caching, logging, Swagger/OpenAPI metadata, and the settings in `appsettings*.json` that the code reads (with their shipped values; never copy secrets into any output).
6. Do not use the call graph files (`agents.validator.inputs.callGraphGlob`), the architecture document, the READMEs or any other agent's output as a source: they come from an earlier scan. The database document may be read only for stored procedure text, which is not in the source root.
7. Resolve behavior defined in external packages from the compiled assemblies in the build output (`<source root>/<Api project>/bin/Debug` or `Release`) instead of leaving it unknown: create a temporary console project outside the repo (for example in the temp folder) that references the assemblies, read request/response types by reflection (property types, defaults, validation attributes, JSON names), and call the response helper and the middlewares with sample requests to see the real status codes and bodies. Record each fact with the package, version and the date observed; delete the temporary project afterwards. Whatever still cannot be observed stays `(Confirm)`.

## Output
An in-memory inventory (or a short table in the reply) with one row per endpoint and the list of source files read for it. For each endpoint it holds the complete trace described in step 4 and the external facts from step 7. Report any `.csproj` listed in the solution that is missing on disk.

## Rules
- Every endpoint in the inventory must be backed by a file and line in the code.
- Do not skip endpoints that look internal, such as token or health endpoints; ask the user only if their scope is unclear.
- Do not modify source code.
