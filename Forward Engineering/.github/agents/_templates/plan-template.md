# Implementation Plan: [Feature Name]
 
> **Service type:** [Orchestration | Domain]
> **SPEC.md approved:** [Yes — link or date]
> **Author:** [Name]
> **Last updated:** [Date]
 
---
 
## Context
 
[One paragraph: what we are building, which service owns it, key technical
decisions made in SPEC.md, and why. Reference the confirmed service type and
note whether Fondy, Pub/Sub, or Cloud Spanner are in scope.]
 
---
 
## Architecture Decisions
 
| Decision | Choice | Rationale |
|---|---|---|
| API style | REST — ASP.NET Core MVC `*Controller` | Consistent with existing `OrdersController`, `InventoryController` conventions |
| Versioning | `api/v{version:apiVersion}/[controller]` via `AddApiVersioning` | Matches existing route pattern across all services |
| Request validation | FluentValidation pipeline behaviour (`ValidationBehaviour<,>`) | Keeps controllers thin; validation errors returned as RFC 7807 `ProblemDetails` |
| CQRS / application layer | MediatR `*Command` / `*Query` + `*Handler` in `Features/{Name}/` | Consistent with existing feature folder structure |
| ORM / database | EF Core + `Google.Cloud.EntityFrameworkCore.Spanner` | Existing Spanner provider; all PKs are `Guid` to avoid hotspots |
| Object mapping | AutoMapper `*Profile` | Existing `OrderProfile`, `CustomerProfile` convention |
| HTTP resilience | Polly named policies via `ResilienceExtensions.cs` | Centrally registered; retry, circuit-breaker, and timeout per downstream |
| Payment gateway | Fondy via `IPaymentGateway` typed client | HMAC-SHA512 webhook validation; idempotency key on every charge/refund |
| Eventing | Google Cloud Pub/Sub via `IPublisherClient` / `ISubscriberClient` | At-least-once delivery; consumers must be idempotent |
| Saga / compensation | MassTransit saga state machine + Pub/Sub transport | Used only when downstream failures require compensating transactions |
| Error responses | RFC 7807 `ProblemDetails` on all `4xx` / `5xx` | Consistent error contract across all services |
| Test framework | xUnit + Moq + FluentAssertions | Existing test project convention |
| Integration tests | `WebApplicationFactory<Program>` + Testcontainers (Spanner emulator) | No live Spanner or Fondy endpoint called in CI |
 
_Remove rows that do not apply to this feature. Add rows for decisions specific
to this feature._
 
---
 
## Risk Register
 
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Spanner hotspot on PK | Low — `Guid` PKs used | High | Confirm all new entities use `Guid`; never `int` identity |
| Interleaved table design error | Medium | High | Review parent–child relationship with DBA before migration |
| EF Core / Spanner LINQ limitation | Medium | Medium | Validate all LINQ queries against Spanner emulator in integration tests |
| Fondy duplicate webhook delivery | Medium | High | Idempotency key stored in `ProcessedWebhooks` table; duplicate returns HTTP 200 immediately |
| Fondy HMAC-SHA512 signature bypass | Low | Critical | Signature validated before any payload processing; failure = HTTP 400, no processing |
| PCI-DSS scope creep | Low | Critical | No raw card data in logs, DB, or request bodies; Fondy handles card capture |
| Pub/Sub message loss (no dead-letter) | Low | High | Dead-letter topic configured in `appsettings.json` before any topic is used |
| Pub/Sub consumer not idempotent | Medium | High | Consumer checks for existing processed `messageId` before acting |
| Polly circuit-breaker trips in CI | Medium | Medium | Integration tests use `NoOpPolicy` or WireMock stubs; never real downstream |
| MassTransit saga state lost on restart | Medium | High | Saga state persisted to Spanner / Redis; in-memory state machine rejected in review |
| Cloud Spanner migration on live data | Medium | High | Migration script reviewed and tested on staging Spanner instance first |
| `HttpClient` instantiated with `new` | Low | Medium | Code review checklist; builder coding standards gate blocks merge |
 
_Remove rows that do not apply. Add feature-specific risks._
 
---
 
## Dependency Graph
 
Read SPEC.md `## Service Type` to confirm which chain applies.
Delete the chain that does not apply.
 
### Domain service dependency chain
 
```
1.  Cloud Spanner DDL (CREATE TABLE / ALTER TABLE / CREATE INDEX)
         ↓
2.  EF Core entity class(es)  e.g. Order.cs, OrderItem.cs
         ↓
3.  DbContext — add DbSet<T>, configure Spanner provider in Program.cs
         ↓
4.  IRepository<T> interface  e.g. IOrderRepository
         ↓
5.  Repository implementation  e.g. OrderRepository : IOrderRepository
         ↓
6.  AutoMapper profile  e.g. OrderProfile.cs
         ↓
7.  Request / Response DTOs  e.g. CreateOrderRequest, OrderResponse
         ↓
8.  FluentValidation validator  e.g. CreateOrderRequestValidator
         ↓
9.  MediatR Command / Query + Handler
    e.g. CreateOrderCommand, CreateOrderCommandHandler
         ↓
10. Domain / application service (if business logic not in handler)
         ↓
11. ASP.NET Core Controller action  e.g. OrdersController.Post()
         ↓
12. Program.cs DI registrations (new interfaces / typed clients)
         ↓
13. Unit tests  (Handler, Validator, AutoMapper profile)
         ↓
14. Integration tests  (WebApplicationFactory + Spanner emulator)
```
 
### Orchestration service dependency chain
 
```
1.  Downstream typed client interface(s)
    e.g. IInventoryServiceClient, IPaymentGateway
         ↓
2.  Polly policy registration
    ResilienceExtensions.cs + Program.cs
         ↓
3.  HttpClientFactory typed client implementation(s)
         ↓
4.  [If Pub/Sub] IPublisherClient / ISubscriberClient DI registration
         ↓
5.  [If Fondy webhook] FondySignatureValidator  ← MUST precede webhook controller
         ↓
6.  Request / Response DTOs for the orchestration endpoint
         ↓
7.  MediatR Command / Query + Handler (orchestration logic)
         ↓
8.  [If saga] MassTransit saga state machine + state entity
         ↓
9.  ASP.NET Core Controller action
         ↓
10. Program.cs DI registrations (MassTransit, saga persistence)
         ↓
11. Unit tests  (Handler, mocked typed clients via Moq + WireMock.Net)
         ↓
12. Integration tests  (WebApplicationFactory + WireMock downstream stubs)
```
 
---
 
## Phase 1: [Phase name — Foundation]
 
**Goal:** [Specific working, testable state this phase delivers.
Example: "Developer can run `dotnet ef database update` and the
`Orders` Spanner table is created; `dotnet build` exits 0."]
 
| Task | Description | Layer | Files (max 5) |
|---|---|---|---|
| [Short title] | [One sentence] | [e.g. EF Core entity] | [file list] |
| [Short title] | [One sentence] | [e.g. IRepository] | [file list] |
 
**Checkpoint:**
```
dotnet build --no-incremental                          # exits 0
dotnet test src/*.UnitTests/ --no-build                # all pass
dotnet ef migrations list --project src/<Project>      # migration applied
```
[Specific phase goal: e.g. "`Orders` table exists in Spanner emulator"]
 
---
 
## Phase 2: [Phase name — Application Layer]
 
**Goal:** [What working state this phase delivers.]
 
| Task | Description | Layer | Files (max 5) |
|---|---|---|---|
| [Short title] | [One sentence] | [e.g. MediatR Handler] | [file list] |
| [Short title] | [One sentence] | [e.g. FluentValidation] | [file list] |
 
**Checkpoint:**
```
dotnet build --no-incremental
dotnet test --filter "FullyQualifiedName~[FeatureName]" --no-build
```
[Specific phase goal]
 
---
 
## Phase 3: [Phase name — API & Integration]
 
**Goal:** [What working state this phase delivers.]
 
| Task | Description | Layer | Files (max 5) |
|---|---|---|---|
| [Short title] | [One sentence] | [e.g. Controller action] | [file list] |
| [Short title] | [One sentence] | [e.g. Integration test] | [file list] |
 
**Checkpoint:**
```
dotnet build --no-incremental
dotnet test src/*.IntegrationTests/ --no-build
```
[Specific phase goal: e.g. "POST /api/v1/orders returns HTTP 201 with orderId"]
 
---
 
## [Add Phase N sections as needed — one per plan phase]
 
---
 
## Final Checkpoint
 
- [ ] All success criteria in SPEC.md are met
- [ ] All tests pass:
      `dotnet test src/*.UnitTests/ src/*.IntegrationTests/ --no-build`
- [ ] Solution builds clean:
      `dotnet build --no-incremental`
- [ ] No pending EF Core migrations:
      `dotnet ef migrations list --project src/<Project>` — all applied
- [ ] All Polly policy names in service code match registrations in `Program.cs`
- [ ] All error responses use RFC 7807 `ProblemDetails`
- [ ] No secrets or connection strings hardcoded
- [ ] Fondy HMAC-SHA512 signature validation in place (if Fondy in scope)
- [ ] Pub/Sub dead-letter topic configured (if Pub/Sub in scope)
- [ ] Ready for code review — click `[→ All Tasks Complete — Final Review]`
 
---
 
## Open Questions Resolved
 
_Questions raised in SPEC.md that were answered during planning._
 
| Question | Resolution |
|---|---|
| [Question from SPEC.md] | [Answer and source] |
 
---
 
## New Open Questions
 
_Questions that arose during planning that require human input before
implementation begins._
 
| Question | Blocking which phase? | Owner |
|---|---|---|
| [Question] | [Phase N] | [Name] |
 
 
