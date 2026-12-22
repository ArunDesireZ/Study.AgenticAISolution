# NationalBuying-Svc-PurchaseOrder - UC-012 Feature: Apply Browser And Transport Security

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

Every response carries browser-protection headers, cross-origin browser calls are limited to configured origins, methods and headers, plain HTTP requests are redirected to HTTPS, and HSTS is sent outside Development.

---

## UC-012 Feature: Apply Browser And Transport Security

### Feature Description

1. Validation and exception middleware wrap the pipeline.
2. Security headers are added to every response.
3. CORS decides whether a browser origin may call the API.
4. HTTPS redirection and HSTS protect the transport.

### Acceptance Criteria

#### UC-012-AC1: Security headers on every response
**Given** any request that reaches the header middleware
**When** the response is produced
**Then** it contains `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-XSS-Protection: 1; mode=block` and `Referrer-Policy: strict-origin-when-cross-origin`.

#### UC-012-AC2: CORS origins from configuration
**Given** a browser request with an `Origin` header
**When** CORS is evaluated
**Then** only origins listed in `AllowedOrigins` are allowed (committed value: `http://0.0.0.0:8081`, listed twice); with no configured origins the list is empty and no origin is allowed.

#### UC-012-AC3: CORS methods and headers
**Given** a cross-origin request
**When** CORS is evaluated
**Then** only the methods `GET`, `POST`, `PUT`, `DELETE` and the request headers `Authorization` and `Content-Type` are allowed; other headers (for example the Swagger-documented `Costco-*` headers) are not allowed cross-origin.

#### UC-012-AC4: Preflight caching
**Given** a CORS preflight request
**When** it is answered
**Then** the result may be cached for 10 minutes.

#### UC-012-AC5: HTTPS redirection
**Given** a request over HTTP
**When** it reaches `UseHttpsRedirection`
**Then** it is redirected to HTTPS (in all environments).

#### UC-012-AC6: HSTS outside Development
**Given** the environment is not Development
**When** a response is produced
**Then** the `Strict-Transport-Security` header is sent with `max-age` of 365 days, `includeSubDomains` and `preload`.

#### UC-012-AC7: Validation and exception middleware
**Given** a request
**When** it enters the pipeline
**Then** `ValidationErrorMiddleware` and `ExceptionHandlingMiddleware` are the outermost middleware, so validation failures and unhandled exceptions are converted to responses by the shared package. [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:status codes and response shapes produced]

#### UC-012-AC8: JSON output format
**Given** a controller response
**When** it is serialized
**Then** property names use camelCase (unless a `JsonPropertyName` is set) and the JSON is indented.

---

## Technical Notes & Considerations

### Architecture & Integration Points

All in [ProgramExtensions.cs#L67-L98](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L67-L98) (pipeline) and [L101-L147](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L101-L147) (services).

### Exception Scenarios

| Scenario | Result |
|---|---|
| Origin not in `AllowedOrigins` | No CORS allow headers; browser blocks the call |
| HTTP request | Redirect to HTTPS |

### Data Model Relationships

```
Not applicable.
```

### Configuration & Settings

| Key | Committed value |
|---|---|
| `AllowedOrigins` | `["http://0.0.0.0:8081", "http://0.0.0.0:8081"]` ([appsettings.json#L11-L14](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L11-L14)) |

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/appsettings.json:AllowedOrigins uses a non-TLS wildcard-like host and a duplicate entry]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:Costco-* headers are not in the CORS allowed headers]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:X-XSS-Protection is deprecated in modern browsers]
4. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs:HSTS preload requires registration; confirm intent]

---

## Glossary

| Term | Definition |
|------|-----------|
| **CORS** | Browser mechanism limiting which origins may call an API |
| **HSTS** | Header telling browsers to use HTTPS only |
| **Preflight** | Browser `OPTIONS` check before a cross-origin call |
