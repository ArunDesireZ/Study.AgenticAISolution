# NationalBuying-Svc-PurchaseOrder - UC-002 Feature: Reject Invalid Client Credentials

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

When the client identifier or client secret posted to the token endpoint does not equal the configured values, the service refuses to issue a token and answers HTTP 401 "Invalid client credentials".

---

## UC-002 Feature: Reject Invalid Client Credentials

### Feature Description

1. The caller posts `client_id` and `client_secret`.
2. At least one value differs from `OAuth:ClientId` / `OAuth:ClientSecret`, or a field is missing.
3. The service returns 401 and no token.

### Acceptance Criteria

#### UC-002-AC1: Mismatching identifier or secret is rejected
**Given** `client_id` differs from `OAuth:ClientId` or `client_secret` differs from `OAuth:ClientSecret`
**When** the caller posts the credentials to `POST /api/auth/token`
**Then** the system shall:
- respond with HTTP 401
- return `success=false`, message "Invalid client credentials", `errors=["Invalid client credentials"]`, `statuscode=401`
- not build or sign a token

#### UC-002-AC2: Missing or empty form fields are rejected by model validation
**Given** the caller omits `client_id` or `client_secret`, or posts it empty
**When** the request is bound
**Then** the project has nullable reference types enabled, so the non-nullable `string` form parameters are implicitly required; the framework's automatic model validation answers HTTP 400 before the action runs, and no credential comparison or token creation happens. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Program.cs:response body shape produced for the 400 (ValidationErrorMiddleware)]

#### UC-002-AC3: Comparison is exact
**Given** the supplied value differs only by case or trailing space
**When** the values are compared
**Then** the comparison is an ordinal string inequality (`!=`), so the request is rejected.

#### UC-002-AC4: Empty configured credentials cannot be matched
**Given** the configured `ClientId` and `ClientSecret` are empty strings (committed default)
**When** a caller posts empty values
**Then** model validation rejects the empty fields (AC2) before comparison, so no token is issued; a non-empty pair never equals the empty configured values and is rejected with 401.
[TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/appsettings.json:confirm real credentials are supplied in every environment, otherwise no caller can obtain a token]

#### UC-002-AC5: No log entry
**Given** a rejection
**When** the response is returned
**Then** the controller writes no log entry (it has no logger).

---

## Technical Notes & Considerations

### Architecture & Integration Points

- Same action as UC-001; the branch occurs before any token work.
- No lockout, throttling beyond the global rate limit (UC-011), or audit of failed attempts is implemented.

### Exception Scenarios

| Scenario | Result |
|---|---|
| Mismatching credentials | 401 |
| Missing or empty form fields | 400 (framework model validation) |
| Too many attempts in a minute | 429 (UC-011) |

### Data Model Relationships

```
Not applicable - no database objects.
```

### Configuration & Settings

`OAuth:ClientId`, `OAuth:ClientSecret` ([appsettings.json#L63-L64](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L63-L64)).

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/appsettings.json:empty committed credentials]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs:secrets compared with plain string inequality (not constant-time)]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Client credentials** | Identifier and secret posted as form fields |
| **401** | HTTP "Unauthorized" status |
