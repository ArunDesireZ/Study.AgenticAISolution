# NationalBuying-Svc-PurchaseOrder - UC-002 Reject Invalid Client Credentials - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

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
Api  Controllers/AuthController.cs  GetToken  (credential check branch)  <-- UC-002
     Domain/Constants/ErrorKeys.cs  InvalidClientCredentials
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `AuthController.GetToken` | Credential comparison and 401 response | [AuthController.cs#L59-L64](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59-L64) |
| `ErrorKeys.InvalidClientCredentials` | Message and error code text "Invalid client credentials" | [ErrorKeys.cs#L35](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs#L35) |
| `ApiResponseHelper.CreateError<T>` | Builds the error envelope | external assembly `Costco.Merch.Foundation.ExceptionHandling` |

---

## API Endpoint Details

### Endpoint 1: UC-002 Generate authentication token (rejection branch)

**HTTP Method:** `POST`  
**Route:** `/api/auth/token`  
**Name:** "Generate authentication token"  
**Auth:** Anonymous  
**File Path:** [AuthController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Content-Type` | string | Yes | `application/x-www-form-urlencoded` | Form binding |

#### Request Body Schema

```
client_id=wrong&client_secret=wrong
```

#### Request Body Model

```csharp
public IActionResult GetToken([FromForm] string client_id, [FromForm] string client_secret)
```

#### Response Body Schema (Error)

```json
{
  "success": false,
  "message": "Invalid client credentials",
  "data": null,
  "errors": [ "Invalid client credentials" ],
  "statuscode": 401,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
`message` and `errors[0]` come from `ErrorKeys.InvalidClientCredentials`, `statuscode` from the literal 401 ([AuthController.cs#L61-L64](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L61-L64)); `success`, `data`, `timestamp` values are [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:ApiResponseHelper.CreateError output].

#### Response Model (`CommonResponseDto<object>`)

See Payload Schemas.

#### Processing Flow

1. Read configuration ([L50-L57](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L50-L57)).
2. `client_id != clientId || client_secret != clientSecret` ([L59](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59)).
3. `return StatusCode(401, ApiResponseHelper.CreateError<object>(...))` ([L61-L64](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L61-L64)).

---

## Request/Response Payload Schemas

### Form request (action parameters)

| Property | .NET Type | Nullable | Name | Binding | Validation | Default | Mapped to |
|---|---|---|---|---|---|---|---|
| `client_id` | `string` | non-nullable (nullable context enabled, so implicitly required) | `client_id` | `[FromForm]` | implicit required | `null` | `OAuth:ClientId` ([appsettings.json#L63](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L63)) |
| `client_secret` | `string` | non-nullable (implicitly required) | `client_secret` | `[FromForm]` | implicit required | `null` | `OAuth:ClientSecret` ([appsettings.json#L64](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L64)) |

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`, namespace `...ExceptionHandling.Helpers`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

Source: metadata read from `src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/Costco.Merch.Foundation.ExceptionHandling.dll`.

---

## Database Schema & Tables

Not applicable.

---

## Code Call Flows

### Flow 1: UC-002 Reject Invalid Client Credentials

```
POST /api/auth/token
  -> AuthController.GetToken (AuthController.cs:48)
       -> IConfiguration.GetSection("OAuth") (:50)
       -> mismatch (:59)
       -> ApiResponseHelper.CreateError<object>(ErrorKeys.InvalidClientCredentials, [same], 401) (:61-:64)
       -> StatusCode(401, ...)
```

**Key Code Locations:** [AuthController.cs#L59](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59). Supporting unit test `GetToken_ReturnsUnauthorized_WhenCredentialsMismatch` (UnitTests/Api/Controllers/AuthControllerTests.cs, call-graph [L33](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L33)).

---

## Processing Workflows

### Workflow 1: UC-002 Reject Invalid Client Credentials

1. Caller posts credentials.
2. Controller compares them with configuration.
3. Controller returns 401; no token is created.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-002 BR-1: Either mismatch rejects
`client_id != clientId || client_secret != clientSecret` ([AuthController.cs#L59](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59)).

### UC-002 BR-2: Missing or empty field is rejected by model validation before the comparison
The Api project enables nullable reference types ([Api.csproj#L5](../../src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj#L5)), so `[FromForm] string client_id/client_secret` ([AuthController.cs#L48](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L48)) are implicitly required and `[ApiController]` ([L16](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L16)) returns an automatic 400. The `null` branch of the comparison is therefore not reached for missing fields. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Program.cs:no ApiBehaviorOptions suppression is configured in ProgramExtensions (AddControllers has only JSON options, line 30-36); body shape of the 400 comes from ValidationErrorMiddleware]

### UC-002 BR-3: No failed-attempt tracking
The controller has no `ILogs` dependency ([AuthController.cs#L20-L26](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L20-L26)).

---

## Error Handling & Exception Scenarios

### Error Response Format

`ApiResponseHelper.CreateError<object>(message, new List<string>{ code }, statusCode)` ([AuthController.cs#L61-L64](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L61-L64)).

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-002 | Credentials mismatch | 401 | [AuthController.cs#L59-L64](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59-L64) |
| UC-002 | Missing or empty form field | 400 (framework model validation) | [Api.csproj#L5](../../src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj#L5) |
| UC-002 | Rate limit | 429 | UC-011 |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Not determined from source.

---

## Performance Considerations

### Database Query Optimization

Not applicable.

### API Response Times

Not determined from source.

### Scalability Notes

Stateless. Only the global rate limiter bounds repeated attempts ([ProgramExtensions.cs#L120-L131](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L120-L131)).

---

## Mermaid Sequence Diagrams

### UC-002 Reject Invalid Client Credentials - Success Path (rejection is the expected result)

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as AuthController.GetToken
    Client->>Ctl: POST /api/auth/token (wrong credentials)
    Ctl->>Ctl: compare with OAuth:ClientId / OAuth:ClientSecret
    Ctl-->>Client: 401 Invalid client credentials
```

### UC-002 Reject Invalid Client Credentials - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant RL as Rate Limiter
    participant Ctl as AuthController.GetToken
    Client->>RL: POST /api/auth/token
    alt over 100 requests per minute
        RL-->>Client: 429 Too many requests. Please try again later.
    else
        RL->>Ctl: GetToken
        Ctl-->>Client: 401
    end
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-002 - `Program.cs` / `ValidationErrorMiddleware`: response body shape of the automatic 400 for missing form fields.
2. **[TODO:VERIFY]** UC-002 - `appsettings.json:63-64`: empty committed credentials.
3. **[TODO:VERIFY]** UC-002 - `Costco.Merch.Foundation.ExceptionHandling`: values produced by `CreateError`.
