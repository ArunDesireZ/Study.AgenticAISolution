# NationalBuying-Svc-PurchaseOrder - UC-011 Feature: Limit Request Rate

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

A global fixed-window rate limiter allows at most 100 requests per minute per partition and refuses the rest with HTTP 429 "Too many requests. Please try again later." It applies to every endpoint, including the token endpoint and Swagger.

---

## UC-011 Feature: Limit Request Rate

### Feature Description

1. Each request is assigned to a partition.
2. The partition may make 100 requests per 1-minute window; there is no queue.
3. Requests over the limit are rejected with 429 and a plain-text message.

### Acceptance Criteria

#### UC-011-AC1: Fixed window of 100 requests per minute
**Given** a partition has made fewer than 100 requests in the current 1-minute window
**When** another request arrives
**Then** the request is allowed to continue.

#### UC-011-AC2: Excess requests rejected
**Given** a partition has used all 100 permits in the window
**When** another request arrives
**Then** the system responds HTTP 429 with the plain-text body "Too many requests. Please try again later." (not the JSON envelope).

#### UC-011-AC3: No queueing
**Given** the limit is reached
**When** a request arrives
**Then** it is rejected immediately (`QueueLimit = 0`).

#### UC-011-AC4: Automatic replenishment
**Given** a new window starts
**When** the 1-minute window elapses
**Then** permits are replenished automatically (`AutoReplenishment = true`).

#### UC-011-AC5: Partition key
**Given** a request
**When** the partition is chosen
**Then** the key is the authenticated user name, or the `Host` header when the name is null. The limiter runs before authentication in the pipeline, so the user name is not yet populated and the key is effectively the `Host` header; all callers of the same host share one bucket. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:confirm partitioning behaviour at runtime]

#### UC-011-AC6: Scope
**Given** the limiter is a global limiter
**When** any endpoint is called
**Then** the same limit applies to `POST /api/auth/token`, both purchase order endpoints and the Swagger endpoints.

---

## Technical Notes & Considerations

### Architecture & Integration Points

`AddRateLimiter` ([ProgramExtensions.cs#L120-L139](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L120-L139)) and `app.UseRateLimiter()` ([L85](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L85)).

### Exception Scenarios

| Scenario | Result |
|---|---|
| 101st request in a window | 429 |

### Data Model Relationships

```
Not applicable - in-memory limiter state.
```

### Configuration & Settings

All values are hard-coded; there are no configuration keys.

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:partition key evaluated before authentication (UseRateLimiter at line 85, UseAuthentication at line 94)]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:limits are hard-coded; confirm they should be configurable]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs:429 is declared for the token endpoint only]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Fixed window** | Counter that resets at the end of each fixed time window |
| **Partition** | Group of requests sharing one counter |
| **429** | HTTP "Too Many Requests" status |
