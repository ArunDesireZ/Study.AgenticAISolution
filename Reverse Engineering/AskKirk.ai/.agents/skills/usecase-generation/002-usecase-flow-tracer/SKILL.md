---
name: 002-usecase-flow-tracer
description: 'Step 2 of the Use Case Generation pipeline. Traces each use case from controller action through application services, validators, domain logic, and repositories using the call-graph JSON plus source reading. Use to derive main flow, alternate flows, validation rules, and business rules.'
user-invocable: false
---

# Use Case Flow Tracer

## When to Use
After `001-usecase-identifier`, for every use case in the catalog.

## Inputs
Paths come from `agents.config.json` key `agents.usecases` (`cfg`); `{{SolutionName}}` is read from `cfg.solution.configFile` (`cfg.solution.nameKey`).
- Use case catalog from step 001.
- Call graph: `cfg.inputs.callGraph.path` (shape: `methods.<Key>.{Signature, File, Line, Calls[], ExternalCalls[]}`).
  If missing or stale, run the `run-callgraph` flow (`agents.usecases.inputs.callGraphSkill`) first.
- Source under `cfg.inputs.sourceGlob`'s root (Application, Domain, Infrastructure).

## Procedure
1. Look up the controller action in `methods` by its method name, filtering by `File` to the source root path (the graph also contains
   `UnitTests` methods — ignore those for flow tracing).
2. Walk `Calls[]` (internal edges) depth-first until reaching repositories/infrastructure. Record the ordered chain with
   `file:line` for each hop. Note: keys are method names, so on name collisions disambiguate using `Signature` and `File`.
3. Record `ExternalCalls[]` that matter to the business flow (EF Core/Dapper/ADO.NET, `HttpClient`, `ILogger`, cache, JWT/auth,
   message bus). Ignore trivial BCL/LINQ calls.
4. Read each method body in the chain and extract:
   - **Main flow**: ordered business steps in plain language (not method names).
   - **Alternate / exception flows**: early returns, `if` guards, `NotFound`/`BadRequest`/`Unauthorized`/`Conflict` results, `throw`s,
     `try/catch` handlers.
   - **Validation rules**: FluentValidation/DataAnnotations/manual checks from `Application/Validation/` and request models,
     with the exact constraint (required, length, range, format).
   - **Business rules**: conditional logic and calculations in services/domain, stated as testable rules (`BR-1`, `BR-2`, ...).
   - **Preconditions / postconditions**: auth required, state that must exist, state changed on success (exclude authentication/authorization and other pipeline preconditions).
5. Check call-graph gaps: interface calls resolved only to the interface (DI) — find the concrete implementation via the DI
   registrations in `DependencyInjection.cs` and continue the trace there.
6. Capture error-to-HTTP mapping only for outcomes produced by the use case's own logic (status codes, problem details); ignore global exception handler/middleware and other pipeline behavior.

## Output
Per use case (endpoint): `{ scenarios: [{ id, mainFlow[] | alternateFlow[], validationRules[], businessRules[], errorMapping }], preconditions[], postconditions[], callChain[] }`
(the main flow is scenario S1; every alternate/exception flow, and validation rejection is its own scenario with its own ID)
passed to `003-usecase-data-mapper`.

## Rules
- Every step must be backed by a `file:line`. If a step can't be confirmed, write `Not determined from source`.
- Describe behavior, not implementation names, in flow steps; put method names in the *Source Trace* section only.
- Tag every rule, flow, and error mapping with the scenario ID(s) it belongs to so the documents can group them per scenario.
