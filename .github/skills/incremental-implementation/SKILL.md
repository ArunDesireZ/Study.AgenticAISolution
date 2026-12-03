---
name: incremental-implementation
description: Delivers changes incrementally using vertical slices. Use when
  implementing any feature or change that touches more than one file. Tailored
  for a .NET 8 / C# / ASP.NET Core MVC / EF Core / Cloud Spanner / Pub/Sub /
  Fondy / Polly / MediatR / Order Management stack. Aligns with the builder
  agent's one-task-per-session rule and layer file map.
---
 
# Incremental Implementation
 
## Overview
 
Build in thin vertical slices — implement one task, test it, verify it, then
stop for human review. Avoid implementing an entire feature in one pass.
Each increment must leave the system in a compilable, testable state.
 
This skill aligns with the `builder` agent. Each "increment" here corresponds
to exactly one task in TASKS.md. **Never implement more than one task per
builder session.**
 
---
 
## When to Use
 
- Implementing any multi-file change from TASKS.md
- Building a new feature following an approved PLAN.md
- Refactoring existing code one layer at a time
- Any time you are about to write more than ~50 lines before running tests
 
**When NOT to use:** Single-file, single-method changes where the scope is
already minimal and no layer dependencies are involved.
 
---
 
## The Increment Cycle
 
```
┌──────────────────────────────────────────────────┐
│                                                  │
│  Pick task from TASKS.md                        │
│       │                                          │
│       ▼                                          │
│  Write failing test (RED)                        │
│       │                                          │
│       ▼                                          │
│  Implement minimum code (GREEN)                  │
│       │                                          │
│       ▼                                          │
│  Refactor — run dotnet test after every change   │
│       │                                          │
│       ▼                                          │
│  Mark [x] Complete in TASKS.md                  │
│       │                                          │
│       ▼                                          │
│  ⏸ STOP — report to human, wait for approval    │
│       │                                          │
│       ▼                                          │
│  Next task (only after human clicks approve)     │
│                                                  │
└──────────────────────────────────────────────────┘
```
 
---
 
## Slicing Strategy — Vertical Slices (Always)
 
Build one complete path through the .NET stack per task. Never build an entire
layer across all features before moving to the next layer.
 
**Wrong (horizontal slicing):**
```
Task 1: All EF Core entities
Task 2: All repositories
Task 3: All MediatR handlers
Task 4: All controllers
```
 
**Correct (vertical slicing):**
```
Task 1: Operator can create an order
        → Spanner DDL migration + Order entity + IOrderRepository
          + CreateOrderCommand + CreateOrderCommandHandler
          + OrdersController POST + unit test
 
Task 2: Operator can retrieve an order
        → GetOrderQuery + GetOrderQueryHandler
          + OrdersController GET + unit test
 
Task 3: Operator can list orders by customer
        → GetOrdersByCustomerQuery + Handler + Controller GET + unit test
```
 
Each task delivers working, testable functionality. A task that only adds an
entity with no handler or controller is a horizontal slice — split or expand it.
 
---
 
## Layer File Map
 
Touch only the files appropriate to the current task's layer.
Do not edit files outside this map without flagging it first.
 
**Domain service layers:**
 
| Layer | Files to create or edit |
|---|---|
| Spanner DDL migration | `src/<Svc>/Migrations/<timestamp>_<Name>.cs`, `<DbContext>ModelSnapshot.cs` |
| EF Core entity | `src/<Svc>/Domain/Entities/<Entity>.cs` |
| DbContext / Program.cs | `src/<Svc>/Infrastructure/Persistence/<DbContext>.cs`, `Program.cs` |
| IRepository interface | `src/<Svc>/Domain/Interfaces/I<Entity>Repository.cs` |
| Repository implementation | `src/<Svc>/Infrastructure/Persistence/<Entity>Repository.cs`, `Program.cs` |
| AutoMapper profile | `src/<Svc>/Application/Mappings/<Entity>Profile.cs` |
| Request / Response DTOs | `src/<Svc>/Application/Features/<Feature>/<Name>Request.cs`, `<Name>Response.cs` |
| FluentValidation validator | `src/<Svc>/Application/Features/<Feature>/<Name>Validator.cs` |
| MediatR Command / Query | `src/<Svc>/Application/Features/<Feature>/<Name>Command.cs` |
| MediatR Handler | `src/<Svc>/Application/Features/<Feature>/<Name>Handler.cs` |
| Controller action | `src/<Svc>/Api/Controllers/<Entity>Controller.cs` |
 
**Orchestration service layers:**
 
| Layer | Files to create or edit |
|---|---|
| Typed client interface | `src/<Svc>/Application/Clients/I<Downstream>Client.cs` |
| Polly policy registration | `src/<Svc>/Infrastructure/Resilience/ResilienceExtensions.cs`, `Program.cs` |
| HttpClientFactory typed client | `src/<Svc>/Infrastructure/Clients/<Downstream>Client.cs`, `Program.cs` |
| Pub/Sub registration | `src/<Svc>/Infrastructure/Messaging/PubSubExtensions.cs`, `Program.cs` |
| Fondy signature validator | `src/<Svc>/Infrastructure/Payments/FondySignatureValidator.cs` |
| Fondy typed client | `src/<Svc>/Infrastructure/Payments/FondyClient.cs`, `Program.cs` |
| MediatR Command / Handler | `src/<Svc>/Application/Features/<Feature>/<Name>Command.cs`, `<Name>Handler.cs` |
| MassTransit saga | `src/<Svc>/Application/Sagas/<Name>StateMachine.cs`, `<Name>State.cs` |
| Controller action | `src/<Svc>/Api/Controllers/<Name>Controller.cs` |
 
---
 
## Implementation Rules
 
### Rule 0 — Simplicity First
 
Before writing any code, ask: "What is the simplest thing that satisfies the
acceptance criteria in TASKS.md?"
 
After writing code, check:
- Can this be done in fewer lines?
- Is this abstraction earning its complexity?
- Am I building for a hypothetical future requirement not in SPEC.md?
 
Implement the obvious, correct version first. Optimise only when a test proves
it is necessary.
 
### Rule 0.5 — Scope Discipline
 
Touch only the files listed in the current task's layer file map.
 
Do NOT:
- Clean up unrelated code in files you happen to open
- Refactor `Program.cs` registrations beyond what the current task needs
- Add FluentValidation rules not specified in SPEC.md `## Validation Rules`
 
If you notice something worth improving outside the current task:
 
```
NOTICED BUT NOT TOUCHING:
- OrderRepository.cs has a missing CancellationToken on one method (unrelated to this task)
→ Shall I create a follow-up task for this?
```
 
### Rule 1 — One Task at a Time
 
Each increment is exactly one TASKS.md task. Do not combine two tasks into one
builder session, even if they seem small.
 
### Rule 2 — Keep It Compilable
 
After each increment:
- `dotnet build --no-incremental` must exit 0
- `dotnet test --no-build` must show zero regressions
 
### Rule 3 — Feature Flags for Incomplete Features
 
If a feature spans multiple tasks and must be merged incrementally:
 
```csharp
// appsettings.json
"FeatureFlags": {
  "EnableOrderSharing": false
}
 
// Usage
if (_configuration.GetValue<bool>("FeatureFlags:EnableOrderSharing"))
{
    // New sharing logic
}
```
 
Never use `#if` preprocessor directives for feature flags in .NET Core —
use `IConfiguration`.
 
### Rule 4 — Rollback-Friendly
 
- New files (entities, handlers, validators) are easy to revert
- `Program.cs` changes should be additive — one new `AddScoped` line per task
- EF Core migrations must have a corresponding `Down()` method
- Never modify an existing migration that has been applied to staging or production —
  always add a new migration
 
---
 
## Increment Checklist
 
After each increment, before stopping for human review:
 
- [ ] Task title did not contain "and" (if it did, it should have been split)
- [ ] Only files in the current task's layer file map were touched
- [ ] Failing test was written and confirmed RED before implementation
- [ ] `dotnet test --filter "FullyQualifiedName~[TaskTest]" --no-build` — PASS
- [ ] `dotnet test --no-build` — zero regressions
- [ ] `dotnet build --no-incremental` — exits 0
- [ ] Task marked `[x] Complete` in TASKS.md
- [ ] All applicable coding standards checklist items confirmed (see builder.md)
 
---
 
## .NET-Specific Coding Standards (Summary)
 
These are hard gates — do not mark a task complete if any applicable item fails.
 
**Always:**
- `async`/`await` all the way through — no `async void`, no `.Result`, no `.Wait()`
- `CancellationToken` threaded through every `async` call chain
- Nullable reference types enabled — no unresolved `CS8600` warnings
- `IHttpClientFactory` or typed client — never `new HttpClient()`
- `ILogger<T>` — never `Console.WriteLine`
- Structured log properties in PascalCase (`OrderId`, not `orderId`)
- RFC 7807 `ProblemDetails` for all `4xx`/`5xx` responses — never bare strings
- `Guid` PKs — never `int` auto-increment (avoids Spanner hotspots)
- `SaveChangesAsync(ct)` — never `SaveChanges()`
- Polly named policy from `ResilienceExtensions.cs` — never inline `Policy.Handle<>()`
 
**Fondy (if in scope):**
- HMAC-SHA512 signature validated before any webhook payload processing
- Idempotency key header sent on every charge and refund
 
**Pub/Sub (if in scope):**
- `IPublisherClient` injected — never instantiated directly
- All messages include `CorrelationId` and `EventType` attributes
 
---
 
## Common Rationalizations
 
| Rationalization | Reality |
|---|---|
| "I'll test it all at the end" | Bugs in the handler make the controller test meaningless. Test each layer. |
| "It's faster to do it all at once" | It feels faster until `dotnet test` shows 12 failures and you can't tell which layer broke. |
| "These two tasks are tiny, I'll do both" | One task per session is the rule. Small tasks are fast to approve. Breaking the rule makes reviews harder. |
| "I'll clean up this unrelated code while I'm here" | Scope creep. Note it, don't fix it. |
| "I don't need to add `Down()` to this migration" | You will regret this the first time staging needs a rollback. |
 
---
 
## Verification
 
After completing all increments for a feature:
 
- [ ] Each task was individually tested and approved before the next began
- [ ] `dotnet test src/*.UnitTests/ src/*.IntegrationTests/ --no-build` — all pass
- [ ] `dotnet build --no-incremental` — clean
- [ ] `dotnet ef migrations list --project src/<Project>` — all migrations applied
- [ ] All success criteria in SPEC.md confirmed met
- [ ] No uncommitted changes remain
 
 
