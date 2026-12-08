---
name: spec-driven-development
description: Creates specs before coding. Use when starting a new feature or
  significant change and no specification exists yet. Tailored for a .NET 8 /
  C# / ASP.NET Core MVC / EF Core / Cloud Spanner / Pub/Sub / Fondy / Polly /
  MediatR / Order Management stack. Aligns with the spec-writer, planner,
  task-tracker, and builder agents.
---
 
# Spec-Driven Development
 
## Overview
 
Write a structured specification before writing any code. The spec is the
shared source of truth between you and the human engineer — it defines what
we're building, why, and how we'll know it's done. Code without a spec is
guessing.
 
---
 
## When to Use
 
- Starting a new Order Management feature (order creation, payment, fulfilment)
- Requirements are ambiguous or exist only as a vague idea
- The change touches more than one file or layer
- An architectural decision needs to be made (Spanner schema, Pub/Sub topic,
  Fondy charge vs refund, saga vs simple orchestration)
- The task would take more than 30 minutes to implement
 
**When NOT to use:** Single-line fixes, typo corrections, or changes where
requirements are unambiguous and the affected layer is already established.
 
---
 
## The Gated Workflow
 
Four phases. Do not advance until the human explicitly approves the current phase.
 
```
SPECIFY ──→ PLAN ──→ TASKS ──→ IMPLEMENT
   │          │        │           │
   ▼          ▼        ▼           ▼
 Human      Human    Human       Human
 approves   approves approves   approves
 SPEC.md    PLAN.md  TASKS.md   each task
```
 
Each phase is handled by a dedicated agent. The workflow always starts with
`@spec-writer` — never skip to `@planner` or `@builder` directly.
 
---
 
### Phase 1 — Specify (`@spec-writer`)
 
#### Confirm service type first
 
Before any other question, the spec-writer must confirm whether the service is:
 
- **Domain service** — owns a Cloud Spanner schema; has EF Core entities,
  `IRepository` interfaces, AutoMapper profiles, MediatR handlers
- **Orchestration service** — proxies requests across downstream services;
  owns NO database, no EF Core entities
 
This determines which sections are mandatory in SPEC.md.
 
#### Surface assumptions immediately
 
Before writing any spec content, list what you are assuming:
 
```
ASSUMPTIONS I'M MAKING:
1. Cloud Spanner instance is 'orders-prod' in us-central1
2. EF Core uses Google.Cloud.EntityFrameworkCore.Spanner provider
3. Polly retry: 3 retries, exponential back-off, 2s base
4. Fondy webhook signature uses HMAC-SHA512
5. All PKs are Guid — no int identity columns
→ Correct me now or I'll proceed with these.
```
 
Never silently fill in ambiguous requirements. The spec's entire purpose is
to surface misunderstandings *before* code gets written.
 
#### Mandatory SPEC.md sections
 
Every SPEC.md must contain all applicable sections. Sections marked ★ are
required for all service types.
 
| Section | Required for |
|---|---|
| ★ Overview | All |
| ★ Problem Statement | All |
| ★ Goals | All |
| ★ Non-Goals (Out of Scope) | All |
| ★ Success Criteria (testable) | All |
| ★ API Contract (route, DTOs, ProblemDetails errors) | All |
| ★ Validation Rules (FluentValidation) | All |
| ★ Error Handling & Resilience (Polly policy table) | All |
| ★ Security (JWT, authorisation policy, PCI-DSS if Fondy) | All |
| ★ Logging & Observability (Serilog, GCP Cloud Logging) | All |
| ★ Testing Requirements (xUnit, Moq, Testcontainers) | All |
| ★ Open Questions | All |
| Data Model (EF Core entities + Spanner DDL) | Domain service |
| Repository Contract (`IRepository` method signatures) | Domain service |
| MediatR Commands / Queries | Both |
| AutoMapper Mappings | Domain service |
| Downstream Call Pattern (sequential or Task.WhenAll) | Orchestration service |
| Downstream Service Contracts | Orchestration service |
| Saga / Compensating Transactions | Orchestration service (if saga) |
| Fondy Integration (operation, idempotency key, HMAC) | If Fondy in scope |
| Pub/Sub Topics & Subscriptions (schema, dead-letter) | If Pub/Sub in scope |
 
#### Reframe vague requirements as testable success criteria
 
```
VAGUE REQUIREMENT: "Make the order creation faster"
 
REFRAMED SUCCESS CRITERIA:
- POST /api/v1/orders returns HTTP 201 in < 300 ms p95
- No synchronous downstream calls on the critical path
- Pub/Sub publish is fire-and-forget (non-blocking)
→ Are these the right targets?
```
 
Never accept "make it fast" or "make it work" as a success criterion.
Every criterion must be verifiable with a `dotnet test` command or an
HTTP status code + latency measurement.
 
#### Error responses — always RFC 7807 ProblemDetails
 
All error responses in the spec must follow RFC 7807. Document `type`,
`title`, `status`, and `detail` for every error case:
 
```
HTTP 400 — type: "validation-error", title: "Validation Failed"
HTTP 404 — type: "order-not-found", title: "Order Not Found"
HTTP 409 — type: "duplicate-order", title: "Duplicate Order"
HTTP 502 — type: "downstream-unavailable", title: "Downstream Unavailable"
```
 
Never document a bare string error response.
 
---
 
### Phase 2 — Plan (`@planner`)
 
With the approved SPEC.md, the planner:
 
1. Reads SPEC.md and confirms all mandatory sections are present
2. Searches the codebase for existing `Program.cs` registrations, policy names,
   controller conventions, and entity naming
3. Builds the dependency-ordered PLAN.md following the domain or orchestration
   dependency chain (see `planning-and-task-breakdown` skill)
4. Includes a risk register with stack-specific risks
5. Stops for human review — does NOT proceed to tasks automatically
 
**The `## Downstream Call Pattern` section is the single source of truth for
planner and builder** — it must be in SPEC.md before planning begins for any
orchestration service.
 
---
 
### Phase 3 — Tasks (`@task-tracker`)
 
With the approved PLAN.md, the task-tracker:
 
1. Reads SPEC.md and PLAN.md — confirms all mandatory fields are present
2. Breaks each plan item into atomic tasks (max 5 files, 1–3 acceptance criteria)
3. Writes TASKS.md with real `dotnet` verification commands — no placeholders
4. Adds a checkpoint task at the end of every phase
5. Stops for human review — does NOT hand off to builder automatically
 
---
 
### Phase 4 — Implement (`@builder`)
 
With the approved TASKS.md, the builder:
 
1. Finds the first `[ ] Pending` task
2. Announces the task, its acceptance criteria, and the files it will touch
3. Runs the RED → GREEN → REFACTOR TDD cycle
4. Confirms all applicable coding standards checklist items
5. Marks the task `[x] Complete` in TASKS.md
6. **STOPS** — reports to human and waits for explicit approval before the next task
 
---
 
## Keeping the Spec Alive
 
SPEC.md is a living document:
 
- **Update when the data model changes** — update SPEC.md `## Data Model` first,
  then run `@planner` to update PLAN.md; never change the Spanner schema without
  updating the spec
- **Update when Polly values change** — policy names and thresholds in SPEC.md
  must match `ResilienceExtensions.cs` at all times
- **Update when scope changes** — features added or cut must be reflected in
  `## Non-Goals` or `## Goals`
- **Commit SPEC.md** — it belongs in version control alongside the code
- **Reference SPEC.md in PRs** — link to the section each PR implements
 
---
 
## Common Rationalizations
 
| Rationalization | Reality |
|---|---|
| "This is simple, I don't need a spec" | Simple tasks still need testable success criteria. A five-line spec is fine. |
| "I'll write the spec after I code it" | That's documentation, not specification. The spec's value is forcing clarity before code. |
| "Requirements will change anyway" | That's why the spec is a living document. An outdated spec is still better than no spec. |
| "The Polly values can be decided later" | Polly policy names must be agreed before the planner runs — they drive task ordering. |
| "We can skip the Downstream Call Pattern section" | Planner will stop if it's missing. It's the single source of truth for call pattern decisions. |
 
---
 
## Verification
 
Before moving from Phase 1 (Specify) to Phase 2 (Plan), confirm:
 
- [ ] Service type confirmed (domain or orchestration)
- [ ] All mandatory SPEC.md sections present and filled
- [ ] Success criteria are specific and testable (no vague statements)
- [ ] All error responses documented as RFC 7807 `ProblemDetails`
- [ ] Polly policy table present with named policies and numeric values
- [ ] Fondy section present if payment is in scope
- [ ] Pub/Sub section present (with dead-letter topic) if eventing is in scope
- [ ] Spanner DDL present for domain services
- [ ] `## Downstream Call Pattern` present for orchestration services
- [ ] Open questions listed and owned
- [ ] Human has reviewed and approved SPEC.md
 
 
