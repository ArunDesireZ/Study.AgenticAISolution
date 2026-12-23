# NationalBuying-Svc-PurchaseOrder - UC-010 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-010: Authenticate API Requests

### Diagram UC-010.1: Active token accepted

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Auth as UseAuthentication (OAuth2 introspection handler)
    participant IdP as Identity server (introspection endpoint)
    participant Ev as OnTokenValidated (HandleTokenValidatedAsync)
    participant Authz as UseAuthorization
    participant Ctl as PurchaseOrdersController

    Client->>Auth: GET /api/v1/purchase-orders (Authorization: Bearer token)
    Auth->>IdP: POST introspect (token, ClientId, ClientSecret)
    IdP-->>Auth: active = true, claims
    Auth->>Ev: TokenValidatedContext
    Ev->>Ev: ValidateRoleClaim (no-op), write claims to console
    Auth-->>Authz: authenticated principal
    Authz->>Ctl: Authorize satisfied
    Ctl-->>Client: response of the requested use case
```

---

### Diagram UC-010.2: Missing or inactive token

```mermaid
sequenceDiagram
    actor Client
    participant Auth as UseAuthentication
    participant IdP as Identity server
    participant Ev as OnAuthenticationFailed
    Client->>Auth: GET /api/v1/purchase-orders (no or bad token)
    opt token present
        Auth->>IdP: introspect
        IdP-->>Auth: active = false
        Auth->>Ev: error
        Ev->>Ev: write error and raw token to console
    end
    Auth-->>Client: 401 Unauthorized
```

---

### Diagram UC-010.3: Authorization decision logic

```mermaid
flowchart TD
    A[Incoming request] --> B{Endpoint has Authorize?}
    B -- No: POST /api/auth/token --> Z[Allow anonymous]
    B -- Yes --> C{BYPASS_AUTH defined at build?}
    C -- Yes --> Z
    C -- No --> D{Bearer token present?}
    D -- No --> X[401]
    D -- Yes --> E{Introspection says active?}
    E -- No --> X
    E -- Yes --> F[Run OnTokenValidated: no role check]
    F --> G[Continue to controller]
```
