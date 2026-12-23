# NationalBuying-Svc-PurchaseOrder - UC-012 Apply Browser And Transport Security - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: no business DTOs are used. The CORS policy, HSTS options and response headers are listed with their exact values; framework option types come from ASP.NET Core.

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
Api  ProgramExtensions.ConfigurePipeline:
       UseMiddleware<ValidationErrorMiddleware>    (L70)
       UseMiddleware<ExceptionHandlingMiddleware>  (L71)
       inline security-header middleware           (L74-L81)
       UseCors("DefaultPolicy")                    (L84)
       UseRateLimiter                              (L85)  -> UC-011
       UseHsts (not Development)                   (L87-L90)
       UseHttpsRedirection -> UseAuthentication -> UseAuthorization (L93-L95) -> MapControllers (L98)
     ProgramExtensions.ConfigureSecurityServices: AddCors (L107-L117), AddHsts (L141-L146)
     ProgramExtensions.ConfigureServices: AddJsonOptions (L30-L36)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| Security-header middleware | Adds four response headers | [ProgramExtensions.cs#L74-L81](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L74-L81) |
| `AddCors` / `DefaultPolicy` | Origin, method, header allow-lists | [ProgramExtensions.cs#L107-L117](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L107-L117) |
| `AddHsts` / `UseHsts` | HSTS options and activation | [ProgramExtensions.cs#L141-L146](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L141-L146), [L87-L90](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L87-L90) |
| `UseHttpsRedirection` | HTTP to HTTPS redirect | [ProgramExtensions.cs#L93](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L93) |
| `ValidationErrorMiddleware`, `ExceptionHandlingMiddleware` | Shared error handling (external package) | [ProgramExtensions.cs#L70-L71](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L70-L71) |
| Header constants | Header values | [PurchaseOrderConstant.cs#L47-L50](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L47-L50) |

---

## API Endpoint Details

### Endpoint 1: UC-012 All endpoints (pipeline behaviour)

**HTTP Method:** any  
**Route:** all routes  
**Name:** security pipeline  
**Auth:** none  
**File Path:** [ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L67)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Origin` | string | No | `http://0.0.0.0:8081` | Evaluated by the CORS policy |
| `Access-Control-Request-Method` | string | Preflight | `GET` | Checked against `GET/POST/PUT/DELETE` |
| `Access-Control-Request-Headers` | string | Preflight | `authorization,content-type` | Checked against `Authorization`, `Content-Type` |

#### Request Body Schema

```
OPTIONS /api/v1/purchase-orders
Origin: http://0.0.0.0:8081
Access-Control-Request-Method: GET
```

#### Request Body Model

Not applicable.

#### Response Body Schema (Headers added)

```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload   (not in Development)
```

#### Response Model

Headers only.

#### Processing Flow

1. Error-handling middleware is registered first ([L70-L71](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L70-L71)).
2. Header middleware sets four headers then calls `next` ([L74-L82](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L74-L82)).
3. `UseCors` evaluates the policy ([L84](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L84)).
4. `UseHsts` when not Development ([L87-L90](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L87-L90)); `UseHttpsRedirection` ([L93](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L93)).

---

## Request/Response Payload Schemas

### CORS policy `DefaultPolicy` ([ProgramExtensions.cs#L107-L117](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L107-L117))

| Setting | .NET Type | Value | Source |
|---|---|---|---|
| Origins | `string[]` | `AllowedOrigins` configuration, else `[]` | [L112](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L112); committed `["http://0.0.0.0:8081", "http://0.0.0.0:8081"]` ([appsettings.json#L11-L14](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L11-L14)) |
| Methods | `string[]` | `GET`, `POST`, `PUT`, `DELETE` | [L113](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L113) |
| Headers | `string[]` | `Authorization`, `Content-Type` | [L114](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L114); [PurchaseOrderConstant.cs#L26](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L26), [L61](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L61) |
| Preflight max age | `TimeSpan` | 10 minutes | [L115](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L115) |
| Credentials | - | not allowed (no `AllowCredentials`) | [L107-L117](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L107-L117) |

### `HstsOptions` ([ProgramExtensions.cs#L141-L146](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L141-L146))

| Property | .NET Type | Value | Default |
|---|---|---|---|
| `Preload` | `bool` | `true` | `false` |
| `IncludeSubDomains` | `bool` | `true` | `false` |
| `MaxAge` | `TimeSpan` | `TimeSpan.FromDays(365)` | 30 days |

### Security headers ([ProgramExtensions.cs#L77-L80](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L77-L80))

| Header | Value | Constant |
|---|---|---|
| `X-Content-Type-Options` | `nosniff` | `XContentTypeOptionValue` |
| `X-Frame-Options` | `DENY` | `XFrameOptionValue` |
| `X-XSS-Protection` | `1; mode=block` | `XXSSProtection` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | `ReferrerPolicy` |

### JSON options ([ProgramExtensions.cs#L32-L36](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L32-L36))

| Option | Value |
|---|---|
| `PropertyNamingPolicy` | `JsonNamingPolicy.CamelCase` |
| `WriteIndented` | `true` |

---

## Database Schema & Tables

Not applicable.

---

## Code Call Flows

### Flow 1: UC-012 Apply Browser And Transport Security

```
Request
  -> ValidationErrorMiddleware (:70) -> ExceptionHandlingMiddleware (:71)
  -> header middleware (:74-:81) -> UseCors("DefaultPolicy") (:84)
  -> UseRateLimiter (:85)   [UC-011]
  -> UseHsts (:87-:90, not Development) -> UseHttpsRedirection (:93)
  -> UseAuthentication (:94) -> UseAuthorization (:95) -> MapControllers (:98)
```

**Key Code Locations:** [ConfigurePipeline#L67](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L67); call-graph tests `ConfigureServices_RegistersCorsPolicyAndRateLimiter` ([callgraph.json#L418](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L418)), `ConfigureServices_HstsOptionsConfigured` ([L519](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L519)), `ConfigureServices_JsonOptionsConfigured` ([L674](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L674)).

---

## Processing Workflows

### Workflow 1: UC-012 Apply Browser And Transport Security

1. Every request passes the error-handling middleware and the header middleware.
2. CORS is evaluated for requests with an `Origin`.
3. HSTS and HTTPS redirection apply to transport.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-012 BR-1: Four headers on every response
[ProgramExtensions.cs#L77-L80](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L77-L80).

### UC-012 BR-2: CORS allow-lists
[ProgramExtensions.cs#L112-L115](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L112-L115).

### UC-012 BR-3: HSTS only outside Development
`if (!app.Environment.IsDevelopment()) app.UseHsts();` ([ProgramExtensions.cs#L87-L90](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L87-L90)).

### UC-012 BR-4: HTTPS redirection in every environment
[ProgramExtensions.cs#L93](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L93).

---

## Error Handling & Exception Scenarios

### Error Response Format

Produced by `ValidationErrorMiddleware` and `ExceptionHandlingMiddleware` from `Costco.Merch.Foundation.ExceptionHandling` (external). [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:response shapes and status mapping]

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-012 | Disallowed origin | no CORS headers; browser blocks | [ProgramExtensions.cs#L112](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L112) |
| UC-012 | HTTP request | redirect (307 by default) | [ProgramExtensions.cs#L93](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L93) |

### Retry Logic & Circuit Breaker

Not applicable.

### Timeout Handling

Not applicable.

---

## Performance Considerations

### Database Query Optimization

Not applicable.

### API Response Times

Negligible header overhead.

### Scalability Notes

Stateless.

---

## Mermaid Sequence Diagrams

### UC-012 Apply Browser And Transport Security - Success Path

```mermaid
sequenceDiagram
    actor Browser
    participant MW as Error middleware
    participant Hdr as Header middleware
    participant Cors as UseCors
    Browser->>MW: GET https://host/api/v1/purchase-orders (Origin allowed)
    MW->>Hdr: next
    Hdr->>Hdr: add 4 security headers
    Hdr->>Cors: next
    Cors-->>Browser: response with CORS allow headers and HSTS
```

### UC-012 Apply Browser And Transport Security - Error Path

```mermaid
sequenceDiagram
    actor Browser
    participant Cors as UseCors
    participant Https as UseHttpsRedirection
    Browser->>Cors: request from an origin not allowed
    Cors-->>Browser: no CORS allow headers
    Browser->>Https: GET http://host/api/v1/purchase-orders
    Https-->>Browser: redirect to https
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-012 - `appsettings.json:11-14`: duplicate, non-TLS `AllowedOrigins`.
2. **[TODO:VERIFY]** UC-012 - `ProgramExtensions.cs:114`: Swagger-documented `Costco-*` headers are not CORS-allowed.
3. **[TODO:VERIFY]** UC-012 - `Costco.Merch.Foundation.ExceptionHandling`: middleware status mapping and response shapes.
