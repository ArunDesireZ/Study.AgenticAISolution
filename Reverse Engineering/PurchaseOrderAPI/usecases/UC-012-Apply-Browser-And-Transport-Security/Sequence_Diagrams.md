# NationalBuying-Svc-PurchaseOrder - UC-012 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-012: Apply Browser And Transport Security

### Diagram UC-012.1: Allowed cross-origin call over HTTPS

```mermaid
sequenceDiagram
    autonumber
    actor Browser
    participant MW as Validation and Exception middleware
    participant Hdr as Security header middleware
    participant Cors as UseCors (DefaultPolicy)
    participant Hsts as UseHsts
    participant Https as UseHttpsRedirection
    participant Next as Rate limiter, authentication, controllers

    Browser->>MW: OPTIONS /api/v1/purchase-orders (Origin, preflight)
    MW->>Hdr: next
    Hdr->>Hdr: add nosniff, DENY, 1 mode=block, strict-origin-when-cross-origin
    Hdr->>Cors: next
    Cors-->>Browser: allow origin, GET/POST/PUT/DELETE, Authorization and Content-Type, max-age 10 minutes
    Browser->>MW: GET /api/v1/purchase-orders (Origin)
    MW->>Hdr: next
    Hdr->>Cors: next
    Cors->>Next: pipeline continues (rate limiter, HSTS if not Development, HTTPS redirection, authentication)
    Next-->>Browser: response with security headers and Strict-Transport-Security
```

---

### Diagram UC-012.2: Disallowed origin or plain HTTP

```mermaid
sequenceDiagram
    actor Browser
    participant Cors as UseCors
    participant Https as UseHttpsRedirection
    alt origin not in AllowedOrigins
        Browser->>Cors: request with Origin
        Cors-->>Browser: no Access-Control-Allow-Origin header
    else request over HTTP
        Browser->>Https: GET http://host/api/v1/purchase-orders
        Https-->>Browser: redirect to https
    end
```

---

### Diagram UC-012.3: Decision logic

```mermaid
flowchart TD
    A[Request] --> B[Add 4 security headers]
    B --> C{Origin header present?}
    C -- No --> F[Continue]
    C -- Yes --> D{Origin in AllowedOrigins and method and headers allowed?}
    D -- No --> E[No CORS allow headers]
    D -- Yes --> D2[Add CORS allow headers]
    E --> F
    D2 --> F
    F --> G{Environment is Development?}
    G -- No --> H[Send HSTS 365 days, includeSubDomains, preload]
    G -- Yes --> I[No HSTS]
    H --> J{HTTP?}
    I --> J
    J -- Yes --> K[Redirect to HTTPS]
    J -- No --> L[Continue to authentication]
```
