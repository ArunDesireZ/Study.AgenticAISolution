# NationalBuying-Svc-PurchaseOrder - UC-010 Feature: Authenticate API Requests

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

Calls to the purchase order endpoints must carry a bearer access token that an external identity server confirms as active (OAuth2 token introspection). Requests without an active token are refused with HTTP 401. The token endpoint is the only anonymous endpoint.

---

## UC-010 Feature: Authenticate API Requests

### Feature Description

1. The caller sends `Authorization: Bearer <token>`.
2. The service calls the identity server's introspection endpoint with its own client credentials to check the token.
3. If the token is active, the request continues and the token's claims are echoed to the console; otherwise the request is refused.

### Acceptance Criteria

#### UC-010-AC1: Protected endpoints require authentication
**Given** a request to `GET /api/v1/purchase-orders` or `GET /api/v1/purchase-orders/{poNumber}`
**When** the build does not define `BYPASS_AUTH`
**Then** the controller's `[Authorize]` requires an authenticated user.

#### UC-010-AC2: Token validated by introspection
**Given** a bearer token
**When** the request reaches the authentication middleware
**Then** the token is validated against `OAuth:IntrospectionEndpoint` (default `https://loginnp.costco.com/as/introspect.oauth2`) using `OAuth:ClientId` and `OAuth:ClientSecret`.

#### UC-010-AC3: Active token accepted
**Given** the identity server reports the token as active
**When** validation completes
**Then** `OnTokenValidated` runs: the role-claim check is a no-op (its body is commented out) and every claim is written to the console; any exception in this step is caught and written to the console.

#### UC-010-AC4: Missing or inactive token rejected
**Given** the header is missing, malformed or the token is inactive
**When** the request is authorized
**Then** the request is refused with HTTP 401; `OnAuthenticationFailed` writes the error and the raw token to the console. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:body of the 401 from the introspection handler; Swagger documents a JSON envelope]

#### UC-010-AC5: No role or scope enforcement
**Given** a valid token
**When** the request is authorized
**Then** no role, scope or policy is checked: `[Authorize]` has no roles or policy, and `ValidateRoleClaim` is empty.

#### UC-010-AC6: Anonymous endpoint
**Given** a request to `POST /api/auth/token`
**When** authorization is evaluated
**Then** no authentication is required (UC-001, UC-002).

#### UC-010-AC7: Bypass build
**Given** the compilation symbol `BYPASS_AUTH` is defined
**When** the project is built
**Then** `[Authorize]` is omitted from `PurchaseOrdersController` and the endpoints are anonymous.

#### UC-010-AC8: Middleware order
**Given** the request pipeline
**When** a request arrives
**Then** the order is validation and exception middleware, security headers, CORS, rate limiter, HSTS (non-development), HTTPS redirection, authentication, authorization, controllers.

---

## Technical Notes & Considerations

### Architecture & Integration Points

External dependency: identity server introspection endpoint (secondary actor). Authentication scheme `OAuth2IntrospectionDefaults.AuthenticationScheme` is the default scheme ([ProgramExtensions.cs#L223](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L223)); the locally issued token of UC-001 is signed with a symmetric key and is not an introspection token. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:whether tokens from UC-001 are accepted]

### Exception Scenarios

| Scenario | Result |
|---|---|
| No / invalid / inactive token | 401 |
| Identity server unreachable | Not determined from source |

### Data Model Relationships

```
Not applicable - no database objects.
```

### Configuration & Settings

| Key | Committed value | Purpose |
|---|---|---|
| `OAuth:IntrospectionEndpoint` | `https://loginnp.costco.com/as/introspect.oauth2` | Introspection URL |
| `OAuth:ClientId` / `OAuth:ClientSecret` | empty | Credentials used to call introspection |

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:ValidateRoleClaim is commented out, so no role is enforced (lines 278-286)]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:raw bearer token and all claims are written to the console (lines 236-248, 270)]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:services.BuildServiceProvider() is called inside the options callback (line 226)]
4. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/appsettings.json:empty introspection client credentials]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Token introspection** | OAuth2 call that asks the identity server whether a token is active |
| **BYPASS_AUTH** | Compilation symbol that removes `[Authorize]` from the purchase order controller |
