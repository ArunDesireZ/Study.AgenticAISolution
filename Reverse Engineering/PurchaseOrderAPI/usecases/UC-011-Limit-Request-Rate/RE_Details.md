# NationalBuying-Svc-PurchaseOrder - UC-011 Limit Request Rate - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: no business DTOs are used. The limiter options object and the response are listed exactly below; the limiter types come from `System.Threading.RateLimiting` (shared framework).

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [API Endpoint Details](#api-endpoint-details)
3. [Request/Response Payload Schemas](#requestresponse-payload-schemas)
4. [Database Schema & Tables](#database-schema--tables)
5. [Code Call Flows](#code-call-flows)
6. [Processing Workflows](#processing-workflows)
7. [Eligibility Rules & Business Logic](#eligibility-rules--business-logic)
8. [Error Handling & Exception Scenarios](#error-handling--exception-scenarios)
9. [Performance Considerations](#performance-considerations)
10. [Mermaid Sequence Diagrams](#mermaid-sequence-diagrams)
11. [Open Implementation Questions](#open-implementation-questions)

---

## Architecture Overview

### Service Architecture

```
Api  ProgramExtensions.ConfigureSecurityServices -> AddRateLimiter (GlobalLimiter, OnRejected)   (L120-L139)
     ProgramExtensions.ConfigurePipeline         -> app.UseRateLimiter()                          (L85)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `AddRateLimiter` / `GlobalLimiter` | Fixed-window limiter partitioned by user name or host | [ProgramExtensions.cs#L120-L131](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L120-L131) |
| `OnRejected` | 429 with plain text | [ProgramExtensions.cs#L133-L137](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L133-L137) |
| `UseRateLimiter` | Activates the limiter | [ProgramExtensions.cs#L85](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L85) |

---

## API Endpoint Details

### Endpoint 1: UC-011 All endpoints (global limiter)

**HTTP Method:** any  
**Route:** all routes (`/api/auth/token`, `/api/v{version}/purchase-orders`, `/api/v{version}/purchase-orders/{poNumber}`, `/swagger/*`)  
**Name:** global rate limiter  
**Auth:** none; runs before authentication  
**File Path:** [ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L120)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Host` | string | Yes (HTTP) | `api.example.com` | Used as the partition key when no user name exists ([L124](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L124)) |

#### Request Body Schema

```
Any request.
```

#### Request Body Model

Not applicable.

#### Response Body Schema (Rejected)

```
HTTP/1.1 429 Too Many Requests
Too many requests. Please try again later.
```
Plain text written by `WriteAsync` ([ProgramExtensions.cs#L135-L136](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L135-L136)); `Content-Type` is [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:content type of the 429 response].

#### Response Model

None (string).

#### Processing Flow

1. `PartitionedRateLimiter.Create<HttpContext, string>` selects the partition ([L122-L124](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L122-L124)).
2. `GetFixedWindowLimiter` with the options below ([L125-L131](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L125-L131)).
3. Rejected requests go to `OnRejected` ([L133-L137](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L133-L137)).

---

## Request/Response Payload Schemas

### `FixedWindowRateLimiterOptions` (type `System.Threading.RateLimiting.FixedWindowRateLimiterOptions`, shared framework; values set at [ProgramExtensions.cs#L125-L131](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L125-L131))

| Property | .NET Type | Nullable | Value set | Validation | Default |
|---|---|---|---|---|---|
| `AutoReplenishment` | `bool` | no | `true` | none | `true` |
| `PermitLimit` | `int` | no | `100` | must be >= 0 (framework) | `0` |
| `QueueLimit` | `int` | no | `0` | must be >= 0 (framework) | `0` |
| `Window` | `TimeSpan` | no | `TimeSpan.FromMinutes(1)` | must be > 0 (framework) | `TimeSpan.Zero` |

### Partition key

| Item | .NET Type | Value |
|---|---|---|
| `partitionKey` | `string` | `context.User.Identity?.Name ?? context.Request.Headers.Host.ToString()` ([L124](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L124)) |

### Rejection response

| Item | Value |
|---|---|
| Status code | `429` ([L135](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L135)) |
| Body | `"Too many requests. Please try again later."` ([L136](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L136)) |

---

## Database Schema & Tables

Not applicable.

---

## Code Call Flows

### Flow 1: UC-011 Limit Request Rate

```
Request
  -> UseRateLimiter (ProgramExtensions.cs:85)
       -> GlobalLimiter partition selector (:122-:124)
       -> FixedWindowRateLimiter(PermitLimit 100, Window 1 min, QueueLimit 0) (:125-:131)
       -> [no permit] OnRejected (:133-:137) -> 429 + text
       -> [permit] next middleware (authentication, ...)
```

**Key Code Locations:** [ConfigureSecurityServices#L101](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L101); call-graph test `ConfigureServices_RegistersCorsPolicyAndRateLimiter` ([callgraph.json#L418](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L418)).

---

## Processing Workflows

### Workflow 1: UC-011 Limit Request Rate

1. Request enters the limiter after CORS.
2. A permit is taken from the partition's current window, or the request is rejected.
3. Permitted requests continue.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-011 BR-1: 100 permits per 1-minute window
`PermitLimit = 100`, `Window = TimeSpan.FromMinutes(1)` ([ProgramExtensions.cs#L128-L130](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L128-L130)).

### UC-011 BR-2: No queueing
`QueueLimit = 0` ([ProgramExtensions.cs#L129](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L129)).

### UC-011 BR-3: Partition by user name, else Host
[ProgramExtensions.cs#L124](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L124); `UseRateLimiter` (L85) precedes `UseAuthentication` (L94), so the user name is not yet set.

---

## Error Handling & Exception Scenarios

### Error Response Format

Plain text, not `CommonResponseDto` ([ProgramExtensions.cs#L136](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L136)). Swagger documents a JSON 429 example ([SwaggerDefaultValues.cs](../../src/Costco.NationalApp.PurchaseOrder/SwaggerFilters/SwaggerDefaultValues.cs)) that does not match.

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-011 | More than 100 requests per window per partition | 429 | [ProgramExtensions.cs#L133-L137](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L133-L137) |

### Retry Logic & Circuit Breaker

No `Retry-After` header is set in the handler. Not determined from source otherwise.

### Timeout Handling

Not applicable.

---

## Performance Considerations

### Database Query Optimization

Not applicable.

### API Response Times

In-memory check; negligible.

### Scalability Notes

Counters are per process; with several instances each allows 100 per minute. [TODO:VERIFY:deployment:number of instances]

---

## Mermaid Sequence Diagrams

### UC-011 Limit Request Rate - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant RL as UseRateLimiter
    participant Next as Pipeline
    Client->>RL: request
    RL->>RL: permit available
    RL->>Next: continue
    Next-->>Client: response
```

### UC-011 Limit Request Rate - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant RL as UseRateLimiter
    Client->>RL: request 101 in the window
    RL-->>Client: 429 Too many requests. Please try again later.
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-011 - `ProgramExtensions.cs:85,94,124`: rate limiter runs before authentication, so the partition falls back to the Host header.
2. **[TODO:VERIFY]** UC-011 - `ProgramExtensions.cs:135-136`: content type of the 429 and missing `Retry-After`.
3. **[TODO:VERIFY]** UC-011 - `SwaggerDefaultValues.cs`: documented JSON 429 differs from the plain-text implementation.
