# NationalBuying-Svc-PurchaseOrder - UC-001 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-001: Issue Access Token

### Diagram UC-001.1: Token issued (POST /api/auth/token)

```mermaid
sequenceDiagram
    autonumber
    actor Client as Client Application
    participant Pipe as ASP.NET Pipeline
    participant Ctl as AuthController.GetToken
    participant Cfg as IConfiguration

    Client->>Pipe: POST /api/auth/token (form client_id, client_secret)
    Pipe->>Ctl: GetToken(client_id, client_secret)
    Ctl->>Cfg: Read OAuth and Cache sections
    Cfg-->>Ctl: ClientId, ClientSecret, Scopes, SigningKey, DefaultDurationMinutes
    Ctl->>Ctl: Credentials match
    Ctl->>Ctl: Build claims jti and scope
    Ctl->>Ctl: Sign JwtSecurityToken (HS256, expires UtcNow + 1h)
    Ctl-->>Client: 200 CommonResponseDto with access_token, token_type Bearer, expires_in
```

---

### Diagram UC-001.2: Error path (see UC-002)

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as AuthController.GetToken
    Client->>Ctl: POST /api/auth/token (mismatching credentials)
    Ctl-->>Client: 401 Invalid client credentials
```

---

### Diagram UC-001.3: Token build decision logic

```mermaid
flowchart TD
    A[Credentials match] --> B{OAuth SigningKey configured?}
    B -- Yes --> C[Use configured key]
    B -- No --> D[Use built-in fallback key]
    C --> E[Add jti and scope claims]
    D --> E
    E --> F[Sign HS256, expiry now plus 1 hour]
    F --> G[expires_in = DefaultDurationMinutes x 60]
    G --> H[200 token response]
```
