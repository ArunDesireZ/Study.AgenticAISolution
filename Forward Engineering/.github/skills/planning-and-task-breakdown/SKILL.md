---
name: planning-and-task-breakdown
description: Breaks work into dependency-ordered tasks with dotnet verification
  commands. Use when you have an approved SPEC.md and need to produce PLAN.md
  and TASKS.md. Tailored for a .NET 8 / C# / ASP.NET Core MVC / EF Core /
  Cloud Spanner / Pub/Sub / Fondy / Polly / MediatR / Order Management stack.
  Aligns with the planner and task-tracker agents.
---
 
# Planning and Task Breakdown
 
## Overview
 
Decompose approved specs into small, dependency-ordered tasks with explicit
acceptance criteria and real `dotnet` verification commands. Good task breakdown
is the difference between a builder that completes work reliably and one that
hits unresolvable dependencies mid-implementation.
 
Every task must be small enough to implement, test, and verify in a single
builder session (one task per session is the hard rule).
 
---
 
## When to Use
 
- SPEC.md is approved and PLAN.md needs to be written
- PLAN.md is approved and TASKS.md needs to be written
- A task is too large or vague to hand to the builder
- Implementation order is unclear
- You need to communicate scope to a human reviewer
 
**When NOT to use:** Single-file changes with obvious scope, or when TASKS.md
already contains well-defined tasks that haven't been started.
 
---
 
## The Planning Process
 
### Step 1 — Enter Plan Mode
 
Before writing any plan content, operate in read-only mode:
 
- Read SPEC.md fully — confirm service type, API contract, Polly policy values,
  Fondy scope, Pub/Sub topics, Spanner DDL, and testable success criteria
- Search the codebase for existing `*Controller.cs`, `Program.cs` registrations,
  `*Profile.cs`, and `ResilienceExtensions.cs`
- Note existing naming conventions (controller prefix, feature folder structure)
- Map risks from the SPEC.md risk section
 
**Do NOT write code during planning.** Output is PLAN.md and TASKS.md only.
 
If SPEC.md is missing mandatory sections (Polly policy table, Spanner DDL for
domain services, `## Downstream Call Pattern` for orchestration services), stop
and ask the human to complete the spec before planning.
 
---
 
### Step 2 — Identify the Dependency Graph
 
Use the dependency chain that matches the confirmed service type.
**Never invert this order** — a task whose dependencies haven't been built yet
will fail immediately when the builder picks it up.
 
#### Domain service dependency chain
 
```
1.  Cloud Spanner DDL (CREATE TABLE / ALTER TABLE / CREATE INDEX)
         ↓
2.  EF Core entity class(es)
         ↓
3.  DbContext — add DbSet<T>, configure Spanner provider, register in Program.cs
         ↓
4.  IRepository<T> interface + implementation
         ↓
5.  AutoMapper profile (*Profile.cs)
         ↓
6.  Request / Response DTOs
         ↓
7.  FluentValidation validator
         ↓
8.  MediatR Command / Query + Handler
         ↓
9.  ASP.NET Core Controller action
         ↓
10. Program.cs DI registrations
         ↓
11. Unit tests
         ↓
12. Integration tests (WebApplicationFactory + Spanner emulator)
```
 
#### Orchestration service dependency chain
 
```
1.  Downstream typed client interface(s)
         ↓
2.  Polly policy registration (ResilienceExtensions.cs + Program.cs)
         ↓
3.  HttpClientFactory typed client implementation(s)
         ↓
4.  [If Pub/Sub] IPublisherClient / ISubscriberClient DI registration
         ↓
5.  [If Fondy webhook] FondySignatureValidator  ← MUST precede webhook controller
         ↓
6.  Request / Response DTOs
         ↓
7.  MediatR Command / Query + Handler
         ↓
8.  [If saga] MassTransit saga state machine + state entity
         ↓
9.  ASP.NET Core Controller action
         ↓
10. Program.cs DI registrations
         ↓
11. Unit tests (Handler + mocked typed clients via Moq)
         ↓
12. Integration tests (WebApplicationFactory + WireMock.Net stubs)
```
 
#### Hard ordering rules (non-negotiable)
 
| Rule | Reason |
|---|---|
| Polly policy before any HTTP call that uses it | `InvalidOperationException` at startup if policy missing |
| `FondySignatureValidator` before webhook controller | Webhook must validate signature before processing |
| `IPublisherClient` registration before any `.PublishAsync()` call | `NullReferenceException` at runtime if not registered |
| MassTransit saga registration before saga state machine | Saga transitions have nowhere to persist |
| EF Core entity before repository | Repository generic type depends on entity |
| FluentValidation validator before controller action | `ValidationBehaviour<,>` pipeline depends on registered validator |
 
---
 
### Step 3 — Slice Vertically
 
Each phase delivers working, testable functionality — not a horizontal layer.
 
**Wrong (horizontal slicing):**
```
Phase 1: All Spanner DDL and EF Core entities
Phase 2: All repositories and AutoMapper profiles
Phase 3: All MediatR handlers
Phase 4: All controllers
```
 
**Correct (vertical slicing):**
```
Phase 1 — Foundation
  Task 1: Add Orders Spanner migration + Order entity + IOrderRepository
  Task 2: Add CreateOrderCommand + CreateOrderCommandHandler + unit test
  Checkpoint: dotnet build clean; handler unit test passes
 
Phase 2 — API
  Task 3: Add OrdersController POST action + integration test
  Task 4: Add OrdersController GET action + integration test
  Checkpoint: POST /api/v1/orders returns HTTP 201; GET returns HTTP 200
 
Phase 3 — Edge Cases & Guards
  Task 5: Add CreateOrderRequestValidator + validator unit tests
  Task 6: Add duplicate idempotency key handling + integration test
  Checkpoint: All success criteria in SPEC.md confirmed
```
 
---
 
### Step 4 — Write Tasks
 
Each task follows this structure:
 
```markdown
### Task [N]: [Single sentence title — no "and"]
 
**Layer:** [e.g. EF Core entity | MediatR Handler | Polly policy | Controller]
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/[path/File.cs]`
 
**Acceptance criteria:**
- [ ] [Specific, verifiable criterion — names a file, command output, or HTTP status]
- [ ] [e.g. "`dotnet test --filter FullyQualifiedName~CreateOrderHandler --no-build` passes"]
 
**Verification command:**
`dotnet test --filter "FullyQualifiedName~[TestName]" --no-build`
```
 
**Verification command reference — always use real `dotnet` CLI:**
 
| Layer | Verification command |
|---|---|
| Spanner DDL migration | `dotnet ef database update --project src/<Svc>` |
| EF Core entity / DbContext | `dotnet build --no-incremental` |
| Repository | `dotnet test --filter "FullyQualifiedName~[Entity]Repository" --no-build` |
| AutoMapper profile | `dotnet test --filter "FullyQualifiedName~[Entity]Profile" --no-build` |
| FluentValidation validator | `dotnet test --filter "FullyQualifiedName~[Name]Validator" --no-build` |
| MediatR handler | `dotnet test --filter "FullyQualifiedName~[Name]Handler" --no-build` |
| Controller (unit) | `dotnet test --filter "FullyQualifiedName~[Name]Controller" --no-build` |
| Controller (integration) | `dotnet test src/<Svc>.IntegrationTests/ --no-build` |
| Polly policy | `dotnet test --filter "FullyQualifiedName~PolicyRegistration" --no-build` |
| Fondy signature validator | `dotnet test --filter "FullyQualifiedName~FondySignature" --no-build` |
| Pub/Sub publisher | `dotnet test --filter "FullyQualifiedName~PublisherClient" --no-build` |
| Full solution | `dotnet build --no-incremental && dotnet test --no-build` |
 
Never write `[test command]`, `npm test`, or any non-`dotnet` command.
 
---
 
### Step 5 — Order and Checkpoint
 
Arrange tasks following the dependency chain from Step 2.
Additional ordering rules:
 
1. **High-risk tasks first** — Spanner migration, Fondy signature validator,
   and Polly policy registration go in Phase 1; fail fast on the hardest problems
2. **Checkpoint at end of every phase** — use the checkpoint template below
3. **Never schedule tasks that share files in parallel**
4. **No database tasks in an orchestration service plan** — stop and re-read
   SPEC.md if an EF Core or Spanner task appears for an orchestration service
 
**Checkpoint template:**
 
```markdown
### Task N: Checkpoint — Phase X Complete
 
- [ ] All unit tests pass:
      `dotnet test src/<Svc>.UnitTests/ --no-build`
- [ ] Solution builds clean:
      `dotnet build --no-incremental`
- [ ] No pending EF Core migrations:
      `dotnet ef migrations list --project src/<Svc>` — all applied
- [ ] [Specific phase goal: e.g. "POST /api/v1/orders returns HTTP 201"]
```
 
---
 
## Task Sizing Guidelines
 
| Size | Files | Builder sessions | Action |
|---|---|---|---|
| XS | 1 | 1 | Proceed |
| S | 1–2 | 1 | Proceed |
| M | 3–5 | 1 | Proceed |
| L | 5–8 | Cannot be done in 1 session | **Split** |
| XL | 8+ | — | **Split before planning** |
 
If a task title contains "and" — split it into two tasks.
If acceptance criteria exceed 3 bullet points — split the task.
If the task touches two independent subsystems — split the task.
 
---
 
## Risk Register (Required in PLAN.md)
 
Every PLAN.md must include a risk register. Minimum risks to assess:
 
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Spanner hotspot on PK | Low (use Guid) | High | Confirm all new entities use `Guid` PKs |
| Interleaved table design error | Medium | High | Review with DBA before migration |
| EF Core LINQ not supported by Spanner | Medium | Medium | Validate all LINQ in integration tests against emulator |
| Fondy duplicate webhook causes double-charge | Medium | High | Idempotency key in `ProcessedWebhooks` table |
| Pub/Sub dead-letter topic missing | Low | High | Configure before first publish |
| Pub/Sub consumer not idempotent | Medium | High | Check `messageId` before processing |
| Polly circuit-breaker trips in CI | Medium | Medium | Use WireMock stubs in integration tests |
| MassTransit saga state lost on restart | Medium | High | Durable persistence required |
| `HttpClient` instantiated with `new` | Low | Medium | Builder coding standards gate |
 
---
 
## Common Rationalizations
 
| Rationalization | Reality |
|---|---|
| "I'll figure out the order as I go" | Dependency ordering errors cause builder sessions to fail immediately. Plan it now. |
| "The tasks are obvious" | Write them down. Explicit tasks surface hidden dependencies and forgotten validators. |
| "Planning is overhead" | Planning is the task. A builder without ordered tasks produces a tangled codebase. |
| "I can skip the risk register" | The risk register is mandatory. Skipping it is how Fondy idempotency bugs reach production. |
 
---
 
## Verification
 
Before handing PLAN.md and TASKS.md to the builder, confirm:
 
- [ ] Every task has acceptance criteria (specific, verifiable)
- [ ] Every task has a real `dotnet` verification command (no placeholders)
- [ ] Task dependencies follow the domain or orchestration chain from Step 2
- [ ] No task touches more than 5 files
- [ ] Checkpoints exist at the end of every phase
- [ ] Risk register is present in PLAN.md
- [ ] No database tasks appear in an orchestration service plan
- [ ] Human has reviewed and approved both PLAN.md and TASKS.md
 
 
