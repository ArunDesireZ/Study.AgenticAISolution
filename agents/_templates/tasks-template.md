# Tasks: [Feature Name]
 
> **Service type:** [Orchestration | Domain]
> **PLAN.md approved:** [Yes — link or date]
> **Total tasks:** [N] across [M] phases
> **Author:** [Name]
> **Last updated:** [Date]
 
---
 
## How to use this file
 
- Tasks are in strict dependency order — do not reorder without updating PLAN.md.
- One task per builder session. Mark `[x] Complete` before reporting.
- `[ ] Pending` = not started. `[~] In Progress` = builder active. `[x] Complete` = approved.
- Verification commands must pass before a task is marked complete.
- If a task title contains "and" it must be split before building starts.
 
---
 
## Phase 1: [Phase Name — e.g. Foundation]
 
**Goal:** [Specific working, testable state. e.g. "Cloud Spanner `Orders` table
exists; solution builds clean; no pending migrations."]
 
---
 
### Task 1: [Short title — single sentence, no "and"]
 
**Layer:** [e.g. Spanner DDL migration | EF Core entity | IRepository | Polly policy]
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/[path/to/File1.cs]`
- `src/[ServiceName]/[path/to/File2.cs]`
 
**Acceptance criteria:**
- [ ] [Specific, verifiable criterion.
      e.g. "`Orders` Spanner table created after `dotnet ef database update`"]
- [ ] [e.g. "`Order.cs` has `[Table("Orders")]` and `Guid` PK — no `int` identity"]
- [ ] [`dotnet build --no-incremental` exits 0 with zero warnings on this project]
 
**Verification command:**
```
dotnet ef migrations add [MigrationName] --project src/[ServiceName]
dotnet ef database update --project src/[ServiceName]
dotnet build --no-incremental
```
 
---
 
### Task 2: [Short title]
 
**Layer:** [e.g. EF Core entity]
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/Domain/Entities/[Entity].cs`
- `src/[ServiceName]/Infrastructure/Persistence/[DbContext].cs`
 
**Acceptance criteria:**
- [ ] [`[Entity].cs` properties match DDL in SPEC.md `## Data Model` exactly]
- [ ] [`AppDbContext.DbSet<[Entity]>` registered]
- [ ] [`dotnet build --no-incremental` exits 0]
 
**Verification command:**
```
dotnet build --no-incremental
```
 
---
 
### Task 3: [Short title]
 
**Layer:** [e.g. IRepository interface + implementation]
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/Domain/Interfaces/I[Entity]Repository.cs`
- `src/[ServiceName]/Infrastructure/Persistence/[Entity]Repository.cs`
- `src/[ServiceName]/Program.cs`
 
**Acceptance criteria:**
- [ ] [Interface defines all method signatures from SPEC.md `## Repository Contract`]
- [ ] [Implementation registered as `Scoped` in `Program.cs`]
- [ ] [`dotnet test --filter "FullyQualifiedName~[Entity]Repository" --no-build` passes]
 
**Verification command:**
```
dotnet test --filter "FullyQualifiedName~[Entity]Repository" --no-build
```
 
---
 
### Task 4: Checkpoint — Phase 1 Complete
 
**Status:** `[ ] Pending`
 
**Acceptance criteria:**
- [ ] All unit tests pass:
      `dotnet test src/[ServiceName].UnitTests/ --no-build`
- [ ] Solution builds clean:
      `dotnet build --no-incremental`
- [ ] No pending EF Core migrations:
      `dotnet ef migrations list --project src/[ServiceName]` — all applied
- [ ] [Specific phase goal confirmed:
      e.g. "`Orders` table visible in Spanner emulator"]
 
**Verification command:**
```
dotnet build --no-incremental && dotnet test src/[ServiceName].UnitTests/ --no-build
dotnet ef migrations list --project src/[ServiceName]
```
 
---
 
## Phase 2: [Phase Name — e.g. Application Layer]
 
**Goal:** [Specific working, testable state.
e.g. "`CreateOrderCommandHandler` dispatches correctly; FluentValidation
rejects invalid requests with RFC 7807 `ProblemDetails`."]
 
---
 
### Task 5: [Short title — e.g. Add AutoMapper OrderProfile]
 
**Layer:** AutoMapper profile
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/Application/Mappings/[Entity]Profile.cs`
 
**Acceptance criteria:**
- [ ] [All mappings listed in SPEC.md `## AutoMapper Mappings` are implemented]
- [ ] [`dotnet test --filter "FullyQualifiedName~[Entity]Profile" --no-build` passes]
 
**Verification command:**
```
dotnet test --filter "FullyQualifiedName~[Entity]Profile" --no-build
```
 
---
 
### Task 6: [Short title — e.g. Add CreateOrderRequest DTO and validator]
 
**Layer:** Request / Response DTOs + FluentValidation validator
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/Application/Features/[Feature]/[Name]Request.cs`
- `src/[ServiceName]/Application/Features/[Feature]/[Name]Response.cs`
- `src/[ServiceName]/Application/Features/[Feature]/[Name]Validator.cs`
 
**Acceptance criteria:**
- [ ] [All validation rules from SPEC.md `## Validation Rules` are implemented]
- [ ] [Boundary and null cases each have a dedicated `[Theory]` / `[InlineData]` test]
- [ ] [`dotnet test --filter "FullyQualifiedName~[Name]Validator" --no-build` passes]
 
**Verification command:**
```
dotnet test --filter "FullyQualifiedName~[Name]Validator" --no-build
```
 
---
 
### Task 7: [Short title — e.g. Add CreateOrderCommandHandler]
 
**Layer:** MediatR Command + Handler
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/Application/Features/[Feature]/[Name]Command.cs`
- `src/[ServiceName]/Application/Features/[Feature]/[Name]Handler.cs`
- `src/[ServiceName].UnitTests/Features/[Feature]/[Name]HandlerTests.cs`
 
**Acceptance criteria:**
- [ ] [Handler calls `IOrderRepository` and returns correct `[Name]Response`]
- [ ] [Handler returns `NotFoundResult` / throws `NotFoundException` when entity missing]
- [ ] [`dotnet test --filter "FullyQualifiedName~[Name]Handler" --no-build` passes]
 
**Verification command:**
```
dotnet test --filter "FullyQualifiedName~[Name]Handler" --no-build
```
 
---
 
### Task 8: Checkpoint — Phase 2 Complete
 
**Status:** `[ ] Pending`
 
**Acceptance criteria:**
- [ ] All unit tests pass:
      `dotnet test src/[ServiceName].UnitTests/ --no-build`
- [ ] Solution builds clean:
      `dotnet build --no-incremental`
- [ ] [Specific phase goal confirmed:
      e.g. "`CreateOrderCommandHandler` dispatches and returns `OrderResponse`"]
 
**Verification command:**
```
dotnet build --no-incremental && dotnet test src/[ServiceName].UnitTests/ --no-build
```
 
---
 
## Phase 3: [Phase Name — e.g. API & Integration]
 
**Goal:** [Specific working, testable state.
e.g. "POST /api/v1/orders returns HTTP 201 with `orderId`;
integration test against Spanner emulator passes."]
 
---
 
### Task 9: [Short title — e.g. Add OrdersController POST action]
 
**Layer:** ASP.NET Core Controller
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName]/Api/Controllers/[Entity]Controller.cs`
 
**Acceptance criteria:**
- [ ] [Route matches SPEC.md `## API Contract` exactly:
      `POST /api/v{version:apiVersion}/orders`]
- [ ] [Returns HTTP 201 with `Location` header on success]
- [ ] [Returns RFC 7807 `ProblemDetails` for all error cases in SPEC.md]
- [ ] [`dotnet test --filter "FullyQualifiedName~[Entity]Controller" --no-build` passes]
 
**Verification command:**
```
dotnet test --filter "FullyQualifiedName~[Entity]Controller" --no-build
```
 
---
 
### Task 10: [Short title — e.g. Add integration test for POST /api/v1/orders]
 
**Layer:** Integration test
**Status:** `[ ] Pending`
 
**Files to touch (max 5):**
- `src/[ServiceName].IntegrationTests/Controllers/[Entity]ControllerTests.cs`
 
**Acceptance criteria:**
- [ ] [Happy path: HTTP 201 with valid `orderId` in body]
- [ ] [Invalid request: HTTP 400 `ProblemDetails` with validation errors]
- [ ] [Duplicate idempotency key: HTTP 200 with original response]
- [ ] [`dotnet test --filter "FullyQualifiedName~[Entity]ControllerTests" --no-build` passes]
 
**Verification command:**
```
dotnet test --filter "FullyQualifiedName~[Entity]ControllerTests" --no-build
```
 
---
 
### Task 11: Checkpoint — Phase 3 Complete
 
**Status:** `[ ] Pending`
 
**Acceptance criteria:**
- [ ] All integration tests pass:
      `dotnet test src/[ServiceName].IntegrationTests/ --no-build`
- [ ] All unit tests still pass:
      `dotnet test src/[ServiceName].UnitTests/ --no-build`
- [ ] Solution builds clean:
      `dotnet build --no-incremental`
- [ ] No pending EF Core migrations:
      `dotnet ef migrations list --project src/[ServiceName]`
- [ ] [Specific phase goal confirmed:
      e.g. "POST /api/v1/orders returns HTTP 201 with `orderId`"]
 
**Verification command:**
```
dotnet build --no-incremental
dotnet test src/[ServiceName].UnitTests/ src/[ServiceName].IntegrationTests/ --no-build
dotnet ef migrations list --project src/[ServiceName]
```
 
---
 
## [Add Phase N sections as needed — one section per PLAN.md phase]
 
---
 
## Final Checkpoint
 
**Status:** `[ ] Pending`
 
**Acceptance criteria:**
- [ ] All tasks marked `[x] Complete`
- [ ] All tests pass (unit + integration):
      `dotnet test src/[ServiceName].UnitTests/ src/[ServiceName].IntegrationTests/ --no-build`
- [ ] Solution builds clean:
      `dotnet build --no-incremental`
- [ ] No pending EF Core migrations:
      `dotnet ef migrations list --project src/[ServiceName]`
- [ ] All Polly policy names in service code match `Program.cs` registrations
- [ ] All error responses use RFC 7807 `ProblemDetails`
- [ ] No secrets or connection strings hardcoded
- [ ] Fondy HMAC-SHA512 signature validation confirmed (if Fondy in scope)
- [ ] Pub/Sub dead-letter topic configured (if Pub/Sub in scope)
- [ ] All success criteria in SPEC.md confirmed met
 
**Verification command:**
```
dotnet build --no-incremental
dotnet test src/[ServiceName].UnitTests/ src/[ServiceName].IntegrationTests/ --no-build
dotnet ef migrations list --project src/[ServiceName]
```
 
---
 
## Task Summary
 
| Task | Title | Layer | Status |
|---|---|---|---|
| 1 | [Title] | [Layer] | `[ ] Pending` |
| 2 | [Title] | [Layer] | `[ ] Pending` |
| … | … | … | … |
| N | Final Checkpoint | — | `[ ] Pending` |
 
 
