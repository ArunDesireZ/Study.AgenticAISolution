# NationalBuying-Svc-PurchaseOrder - UC-001 Issue Access Token - Technical Reverse Engineering Details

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
Api  Controllers/AuthController.cs          POST /api/auth/token   <-- UC-001
     Constant/PurchaseOrderConstant.cs      config key names, fallback key
     Domain/Constants/ErrorKeys.cs          message keys
(no Application, Infrastructure or database component is involved)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `AuthController.GetToken` | Validate credentials, build and sign the token, build response | [AuthController.cs#L48](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L48) |
| `PurchaseOrderConstant` | Config key names (`OAuth`, `Cache`, `ClientId`, `ClientSecret`, `Scopes`, `SigningKey`), `Bearer`, `SuperSecretKey` | [PurchaseOrderConstant.cs#L24-L42](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L24-L42) |
| `ErrorKeys` | `TokenGeneratedSuccessfully` = "Token generated successfully" | [ErrorKeys.cs#L40](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs#L40) |
| `ApiResponseHelper` / `CommonResponseDto<T>` | Response envelope | external assembly `Costco.Merch.Foundation.ExceptionHandling` |

---

## API Endpoint Details

### Endpoint 1: UC-001 Generate authentication token

**HTTP Method:** `POST`  
**Route:** `/api/auth/token` ([AuthController.cs#L17](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L17), [L35](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L35))  
**Name:** "Generate authentication token" ([L43-L47](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L43-L47))  
**Auth:** Anonymous (no `[Authorize]`)  
**File Path:** [AuthController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L48)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Content-Type` | string | Yes | `application/x-www-form-urlencoded` | Needed for `[FromForm]` binding |

#### Request Body Schema

```
client_id=<client identifier>&client_secret=<client secret>
```

#### Request Body Model

```csharp
public IActionResult GetToken([FromForm] string client_id, [FromForm] string client_secret)
```

#### Response Body Schema (Success)

```json
{
  "success": true,
  "message": "Token generated successfully",
  "data": { "access_token": "<jwt>", "token_type": "Bearer", "expires_in": 3600 },
  "errors": [],
  "statuscode": 200,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
Envelope member names from `CommonResponseDto<T>` (see Payload Schemas). Values of `success`, `errors`, `timestamp` set by `CreateSuccess` are [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:ApiResponseHelper.CreateSuccess behaviour].

#### Response Model (`CommonResponseDto<object>`)

`Data` is an anonymous object `{ access_token, token_type, expires_in }` ([AuthController.cs#L84-L89](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L84-L89)). Declared statuses: 200, 400, 401, 403, 404, 429, 500 ([L36-L42](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L36-L42)); the action itself produces 200 and 401.

#### Processing Flow

1. Read `OAuth` and `Cache` configuration ([L50-L57](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L50-L57)).
2. Compare credentials ([L59](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59)); mismatch is UC-002.
3. Build claims ([L67-L71](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L67-L71)).
4. Sign and write the token ([L73-L82](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L73-L82)).
5. Return 200 ([L84-L89](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L84-L89)).

---

## Request/Response Payload Schemas

### Form request (no DTO class; action parameters)

| Property | .NET Type | Nullable | Name | Binding | Validation | Default | Mapped to |
|---|---|---|---|---|---|---|---|
| `client_id` | `string` | non-nullable (nullable context enabled, so implicitly required) | `client_id` | `[FromForm]` | implicit required (missing/empty gives automatic 400, UC-002) | `null` | compared with `OAuth:ClientId` |
| `client_secret` | `string` | non-nullable (implicitly required) | `client_secret` | `[FromForm]` | implicit required | `null` | compared with `OAuth:ClientSecret` |

### Success data (anonymous type, [AuthController.cs#L84-L89](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L84-L89))

| Property | .NET Type | JSON name | Value |
|---|---|---|---|
| `access_token` | `string` | `access_token` | `JwtSecurityTokenHandler.WriteToken` output |
| `token_type` | `string` | `token_type` | `"Bearer"` |
| `expires_in` | `int` | `expires_in` | `DefaultDurationMinutes x 60` |

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`, namespace `...ExceptionHandling.Helpers`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

Source: metadata read from the built assembly (`src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/Costco.Merch.Foundation.ExceptionHandling.dll`); property initializers other than the DTO assembly defaults are [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:default values].

### Token contents

| Part | Value | Source |
|---|---|---|
| Algorithm | HmacSha256, key = `OAuth:SigningKey ?? PurchaseOrderConstant.SuperSecretKey` | [AuthController.cs#L57](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L57), [L73-L74](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L73-L74) |
| Claims | `jti` = new GUID; `scope` = scopes joined by a space | [L67-L71](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L67-L71) |
| Issuer / Audience | `null` / `null` | [L76-L77](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L76-L77) |
| Expiry | `DateTime.UtcNow.AddHours(1)` | [L79](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L79) |

---

## Database Schema & Tables

Not applicable - `GetToken` uses only `IConfiguration` ([AuthController.cs#L23-L26](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L23-L26)).

---

## Code Call Flows

### Flow 1: UC-001 Issue Access Token

```
POST /api/auth/token
  -> pipeline (UC-010..UC-012 behaviours apply)
     -> AuthController.GetToken (AuthController.cs:48)
          -> IConfiguration.GetSection("OAuth"/"Cache") (:50-:57)
          -> credential comparison (:59)
          -> JwtSecurityToken / JwtSecurityTokenHandler.WriteToken (:75-:82)
          -> ApiResponseHelper.CreateSuccess(... ErrorKeys.TokenGeneratedSuccessfully, 200) (:84)
```

**Key Code Locations:** [GetToken#L48](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L48); call-graph node `AuthController.GetToken` ([callgraph.json#L1648](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L1648)).

---

## Processing Workflows

### Workflow 1: UC-001 Issue Access Token

1. Caller posts the form fields.
2. Controller reads configuration and validates credentials (match).
3. Controller builds, signs and returns the token.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-001 BR-1: Token is issued only when both credentials match
[AuthController.cs#L59](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L59).

### UC-001 BR-2: Lifetime is one hour
[AuthController.cs#L79](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L79).

### UC-001 BR-3: `expires_in` = `Cache:DefaultDurationMinutes` (default 60) x 60
[AuthController.cs#L52-L53](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L52-L53); [appsettings.json#L16](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L16).

### UC-001 BR-4: Signing key fallback
[AuthController.cs#L57](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L57); [PurchaseOrderConstant.cs#L27](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L27).

### UC-001 BR-5: Scope claim = `OAuth:Scopes` joined by a space
[AuthController.cs#L56](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L56), [L69](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L69); [appsettings.json#L68](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L68).

---

## Error Handling & Exception Scenarios

### Error Response Format

See UC-002.

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-001 | Credential mismatch | 401 | UC-002 |
| UC-001 | Rate limit | 429 | UC-011 |
| UC-001 | Unhandled exception | via `ExceptionHandlingMiddleware` | [ProgramExtensions.cs#L71](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L71); mapping Not determined from source |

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

Stateless; the token is not stored server-side ([AuthController.cs#L48-L90](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs#L48-L90)).

---

## Mermaid Sequence Diagrams

### UC-001 Issue Access Token - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as AuthController.GetToken
    participant Cfg as IConfiguration
    Client->>Ctl: POST /api/auth/token (client_id, client_secret)
    Ctl->>Cfg: GetSection(OAuth), GetSection(Cache)
    Cfg-->>Ctl: configured values
    Ctl->>Ctl: credentials match, sign JwtSecurityToken (HS256, +1h)
    Ctl-->>Client: 200 { access_token, token_type, expires_in }
```

### UC-001 Issue Access Token - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as AuthController.GetToken
    Client->>Ctl: POST /api/auth/token (bad credentials)
    Ctl-->>Client: 401 Invalid client credentials (UC-002)
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-001 - `src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs`: protected endpoints use OAuth2 introspection (lines 216-254); confirm whether tokens issued here are accepted.
2. **[TODO:VERIFY]** UC-001 - `AuthController.cs:79` vs `:52-53`: fixed 1-hour expiry versus cache-derived `expires_in`.
3. **[TODO:VERIFY]** UC-001 - `appsettings.json:63-66`: empty `ClientId`/`ClientSecret` and committed `SigningKey`.
4. **[TODO:VERIFY]** UC-001 - `AuthController.cs:57`: hard-coded fallback key.
5. **[TODO:VERIFY]** UC-001 - `Costco.Merch.Foundation.ExceptionHandling`: values set by `ApiResponseHelper.CreateSuccess` and `CommonResponseDto` initializers.
