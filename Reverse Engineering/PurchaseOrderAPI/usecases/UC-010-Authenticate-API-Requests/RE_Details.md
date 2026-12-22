# NationalBuying-Svc-PurchaseOrder - UC-010 Authenticate API Requests - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: this use case has no business DTOs; the exact structures it uses (configuration section, introspection options, token claims, response envelope) are listed below. `CommonResponseDto<T>` metadata read from `Costco.Merch.Foundation.ExceptionHandling.dll` in `src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`.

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
Api  ProgramExtensions.ConfigureSecurityServices -> AddOAuth2IntrospectionAuthentication   (L105, L216-L254)
     ProgramExtensions.ConfigurePipeline         -> UseAuthentication / UseAuthorization     (L94-L95)
     Controllers/PurchaseOrdersController        -> [Authorize] unless BYPASS_AUTH           (L26-L28)
External: identity server introspection endpoint
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `AddOAuth2IntrospectionAuthentication` | Registers the introspection scheme and events | [ProgramExtensions.cs#L216-L254](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L216-L254) |
| `HandleTokenValidatedAsync` | Logs claims to the console, calls `ValidateRoleClaim` | [ProgramExtensions.cs#L258-L277](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L258-L277) |
| `ValidateRoleClaim` | Empty; check commented out | [ProgramExtensions.cs#L278-L286](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L278-L286) |
| `PurchaseOrdersController` `[Authorize]` | Requires authentication | [PurchaseOrdersController.cs#L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28) |

---

## API Endpoint Details

### Endpoint 1: UC-010 Authentication of `/api/v{version}/purchase-orders*`

**HTTP Method:** `GET` (both purchase order endpoints)  
**Route:** `/api/v{version}/purchase-orders`, `/api/v{version}/purchase-orders/{poNumber}`  
**Name:** applies to "Search Purchase Orders based on specified filters" and "Get a purchase order by number"  
**Auth:** Bearer token via OAuth2 introspection; `POST /api/auth/token` is anonymous ([AuthController.cs#L35](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L35))  
**File Path:** [ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L216)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Read at [ProgramExtensions.cs#L240-L245](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L240-L245) on failure; Swagger scheme at [L177-L183](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L177-L183) |

#### Request Body Schema

```
GET /api/v1/purchase-orders
Authorization: Bearer <token>
```

#### Request Body Model

No body.

#### Response Body Schema (Success)

The response of the protected use case (UC-003, UC-007) after authentication succeeds.

#### Response Model

Not applicable.

#### Processing Flow

1. `app.UseAuthentication()` ([L94](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L94)) runs the introspection handler.
2. On success `OnTokenValidated` runs `HandleTokenValidatedAsync` ([L232-L235](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L232-L235)).
3. `app.UseAuthorization()` ([L95](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L95)) evaluates `[Authorize]`.

---

## Request/Response Payload Schemas

### `OAuth` configuration section (consumed as `IConfiguration`, no DTO class; [appsettings.json#L58-L70](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L58-L70))

| Key | .NET Type read | Nullable | Binding | Validation | Default in code | Committed value | Used by |
|---|---|---|---|---|---|---|---|
| `OAuth:ClientId` | `string` | yes | `oauthSection["ClientId"]` ([L219](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L219)) | none | `null` | `""` | `options.ClientId` ([L228](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L228)) |
| `OAuth:ClientSecret` | `string` | yes | `oauthSection["ClientSecret"]` ([L220](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L220)) | none | `null` | `""` | `options.ClientSecret` ([L229](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L229)) |
| `OAuth:IntrospectionEndpoint` | `string` | yes | `oauthSection["IntrospectionEndpoint"] ?? default` ([L221](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L221)) | none | `https://loginnp.costco.com/as/introspect.oauth2` | same | `options.IntrospectionEndpoint` ([L227](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L227)) |

### Introspection events

| Event | Handler | Behaviour |
|---|---|---|
| `OnTokenValidated` | `HandleTokenValidatedAsync(TokenValidatedContext)` | Reads `context.Principal?.Claims`, calls `ValidateRoleClaim`, writes each `claim.Type: claim.Value` to the console, catches and prints exceptions ([L258-L277](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L258-L277)) |
| `OnAuthenticationFailed` | inline lambda | Writes `context.Error`, extracts the bearer token from the `Authorization` header and writes it ([L236-L249](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L236-L249)) |

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`; the documented 401 example uses this envelope)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

---

## Database Schema & Tables

Not applicable - authentication uses configuration and the identity server only.

---

## Code Call Flows

### Flow 1: UC-010 Authenticate API Requests

```
Request
  -> UseAuthentication (ProgramExtensions.cs:94)
       -> OAuth2Introspection handler (scheme registered :223-:224)
            -> HTTP introspection call to OAuth:IntrospectionEndpoint (:227-:229)
            -> OnTokenValidated -> HandleTokenValidatedAsync (:232-:235 -> :258)
                 -> ValidateRoleClaim (:263 -> :278)   [no-op]
                 -> Console.WriteLine(claims) (:270)
            -> OnAuthenticationFailed (:236-:249) -> Console.WriteLine(error, token)
  -> UseAuthorization (:95) -> [Authorize] on PurchaseOrdersController (PurchaseOrdersController.cs:27)
```

**Key Code Locations:** [AddOAuth2IntrospectionAuthentication#L216](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L216); call-graph node `ConfigureSecurityServices` ([callgraph.json#L1930](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L1930)).

---

## Processing Workflows

### Workflow 1: UC-010 Authenticate API Requests

1. Pipeline reaches `UseAuthentication` after rate limiting and HTTPS redirection.
2. Introspection handler validates the bearer token with the identity server.
3. On success, claims are printed; on failure, the error and token are printed.
4. `UseAuthorization` allows or challenges (401) according to `[Authorize]`.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-010 BR-1: Purchase order endpoints require authentication
`[Authorize]` inside `#if !BYPASS_AUTH` ([PurchaseOrdersController.cs#L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28)).

### UC-010 BR-2: Token authority is the introspection endpoint
[ProgramExtensions.cs#L221-L229](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L221-L229).

### UC-010 BR-3: No role/scope/policy is enforced
`ValidateRoleClaim` body is commented out ([ProgramExtensions.cs#L278-L286](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L278-L286)); `[Authorize]` has no arguments.

### UC-010 BR-4: Token handling errors are swallowed
`HandleTokenValidatedAsync` catches all exceptions and prints them ([ProgramExtensions.cs#L272-L276](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L272-L276)).

---

## Error Handling & Exception Scenarios

### Error Response Format

Introspection challenges are produced by the framework handler, not by `ApiResponseHelper`. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:401 body shape]

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-010 | No bearer token | 401 | [ProgramExtensions.cs#L94-L95](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L94-L95) |
| UC-010 | Inactive / unknown token | 401 | [ProgramExtensions.cs#L236-L249](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L236-L249) |
| UC-010 | Identity server unreachable | Not determined from source | - |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Not determined from source (handler defaults).

---

## Performance Considerations

### Database Query Optimization

Not applicable.

### API Response Times

Each authenticated request depends on a network call to the identity server unless the handler caches results. [TODO:VERIFY:Cnblogs.IdentityModel.AspNetCore.OAuth2Introspection:token cache settings]

### Scalability Notes

`services.BuildServiceProvider()` is invoked inside the options callback ([ProgramExtensions.cs#L226](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L226)) and the variable is unused.

---

## Mermaid Sequence Diagrams

### UC-010 Authenticate API Requests - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant Auth as UseAuthentication
    participant IdP as Identity server
    participant Ctl as PurchaseOrdersController
    Client->>Auth: GET /api/v1/purchase-orders (Bearer token)
    Auth->>IdP: introspect
    IdP-->>Auth: active
    Auth->>Auth: OnTokenValidated (claims to console)
    Auth->>Ctl: authorized
    Ctl-->>Client: use case response
```

### UC-010 Authenticate API Requests - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant Auth as UseAuthentication
    participant IdP as Identity server
    Client->>Auth: GET /api/v1/purchase-orders (no or bad token)
    Auth->>IdP: introspect (if token present)
    IdP-->>Auth: inactive
    Auth-->>Client: 401
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-010 - `ProgramExtensions.cs:278-286`: role claim validation commented out.
2. **[TODO:VERIFY]** UC-010 - `ProgramExtensions.cs:236-248,270`: console output of raw tokens and claims.
3. **[TODO:VERIFY]** UC-010 - `ProgramExtensions.cs:216-254`: whether tokens from UC-001 can pass introspection.
4. **[TODO:VERIFY]** UC-010 - `Cnblogs.IdentityModel.AspNetCore.OAuth2Introspection`: caching and timeout behaviour, 401 body.
5. **[TODO:VERIFY]** UC-010 - `appsettings.json:63-64`: empty introspection client credentials.
