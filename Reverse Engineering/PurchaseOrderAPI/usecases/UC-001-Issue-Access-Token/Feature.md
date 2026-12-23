# NationalBuying-Svc-PurchaseOrder - UC-001 Feature: Issue Access Token

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

A calling application posts its client identifier and client secret and receives a one-hour bearer access token. This use case covers the successful path only; the rejected path is UC-002.

---

## UC-001 Feature: Issue Access Token

### Feature Description

1. The caller posts `client_id` and `client_secret` as form fields.
2. Both values equal the configured client credentials.
3. The service builds a token with a unique id and the configured scopes, signs it, and returns it with the token type and lifetime.

### Acceptance Criteria

#### UC-001-AC1: Token issued for matching credentials
**Given** `client_id` and `client_secret` equal `OAuth:ClientId` and `OAuth:ClientSecret`
**When** the caller posts them to `POST /api/auth/token`
**Then** the system shall:
- respond with HTTP 200 and the message "Token generated successfully"
- return `access_token`, `token_type` = `Bearer` and `expires_in`

#### UC-001-AC2: Token claims
**Given** a token is issued
**When** it is built
**Then** the system shall add a `jti` claim (new GUID per request) and a `scope` claim holding the `OAuth:Scopes` values joined by one space (`api.read api.write` in committed settings); issuer and audience are null.

#### UC-001-AC3: Signing
**Given** a token is built
**When** it is signed
**Then** the system shall use HMAC-SHA256 with `OAuth:SigningKey`, or the built-in fallback key when none is configured.

#### UC-001-AC4: Lifetime
**Given** a token is issued
**When** the expiry is set
**Then** the token expires 1 hour after issue (UTC), and `expires_in` is `Cache:DefaultDurationMinutes` (60 when not configured) x 60 seconds.

#### UC-001-AC5: Response envelope
**Given** a token is issued
**When** the response is built
**Then** the body is a `CommonResponseDto<object>` with `success=true`, the success message, `data={access_token, token_type, expires_in}` and `statuscode=200`. [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:value of success/errors/timestamp set by ApiResponseHelper.CreateSuccess]

---

## Technical Notes & Considerations

### Architecture & Integration Points

- Single action `AuthController.GetToken`; no application service, repository or database access.
- The endpoint is anonymous (no `[Authorize]`).
- The token is signed locally; protected endpoints validate tokens by OAuth2 introspection (see UC-010), so acceptance of this token there is unconfirmed. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:whether locally issued tokens are accepted by protected endpoints]

### Exception Scenarios

See UC-002 (invalid credentials), UC-011 (rate limit).

### Data Model Relationships

```
Not applicable - no database objects.
```

### Configuration & Settings

| Key | Value in committed settings | Purpose |
|---|---|---|
| `OAuth:ClientId` / `OAuth:ClientSecret` | empty strings | Credentials to match |
| `OAuth:Scopes` | `api.read`, `api.write` | `scope` claim |
| `OAuth:SigningKey` | `mysupersecurekeythatisatleast32chars!` | HMAC key |
| `Cache:DefaultDurationMinutes` | 60 | `expires_in` |

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:whether tokens issued here are accepted by protected endpoints]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs:fixed 1-hour expiry versus cache-derived expires_in]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/appsettings.json:empty ClientId/ClientSecret and committed SigningKey; confirm environment overrides]
4. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs:hard-coded fallback signing key]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Access token** | Signed bearer token returned by the endpoint |
| **jti** | Unique token id claim |
| **Scope** | Space-separated permissions in the `scope` claim |
| **Bearer** | Token type; sent as `Authorization: Bearer <token>` |
