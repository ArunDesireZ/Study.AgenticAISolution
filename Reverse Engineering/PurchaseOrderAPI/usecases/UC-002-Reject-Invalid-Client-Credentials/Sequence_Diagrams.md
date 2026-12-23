# NationalBuying-Svc-PurchaseOrder - UC-002 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-002: Reject Invalid Client Credentials

### Diagram UC-002.1: Credentials rejected (POST /api/auth/token)

```mermaid
sequenceDiagram
    autonumber
    actor Client as Client Application
    participant Ctl as AuthController.GetToken
    participant Cfg as IConfiguration

    Client->>Ctl: POST /api/auth/token (client_id, client_secret)
    Ctl->>Cfg: Read OAuth and Cache sections
    Cfg-->>Ctl: Configured ClientId and ClientSecret
    Ctl->>Ctl: client_id != ClientId OR client_secret != ClientSecret
    Ctl-->>Client: 401 CommonResponseDto.CreateError(Invalid client credentials)
```

---

### Diagram UC-002.2: Error path (same as .1; rate limited variant)

```mermaid
sequenceDiagram
    actor Client
    participant RL as Rate Limiter
    participant Ctl as AuthController.GetToken
    Client->>RL: POST /api/auth/token
    alt more than 100 requests in the window
        RL-->>Client: 429 Too many requests. Please try again later.
    else within the limit
        RL->>Ctl: GetToken
        Ctl-->>Client: 401 Invalid client credentials
    end
```

---

### Diagram UC-002.3: Credential decision logic

```mermaid
flowchart TD
    A[Receive client_id and client_secret] --> A1{Both present and not empty?}
    A1 -- No --> Y[400 automatic model validation]
    A1 -- Yes --> B{client_id equals configured ClientId?}
    B -- No --> X[401 Invalid client credentials]
    B -- Yes --> C{client_secret equals configured ClientSecret?}
    C -- No --> X
    C -- Yes --> D[Continue with UC-001]
```
