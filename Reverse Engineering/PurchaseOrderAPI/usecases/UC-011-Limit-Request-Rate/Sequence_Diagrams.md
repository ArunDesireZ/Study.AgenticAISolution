# NationalBuying-Svc-PurchaseOrder - UC-011 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-011: Limit Request Rate

### Diagram UC-011.1: Request within the limit

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant RL as UseRateLimiter (GlobalLimiter)
    participant Next as Rest of the pipeline

    Client->>RL: any request
    RL->>RL: partition = User.Identity.Name or Host header
    RL->>RL: fixed window 1 minute, permits left in window
    RL->>Next: continue
    Next-->>Client: response of the requested use case
```

---

### Diagram UC-011.2: Limit exceeded

```mermaid
sequenceDiagram
    actor Client
    participant RL as UseRateLimiter
    participant OR as OnRejected
    Client->>RL: request number 101 within the window
    RL->>RL: no permit, QueueLimit 0
    RL->>OR: rejected
    OR-->>Client: 429 text/plain Too many requests. Please try again later.
```

---

### Diagram UC-011.3: Decision logic

```mermaid
flowchart TD
    A[Request] --> B[Partition key = user name or Host header]
    B --> C{Permits left in the 1 minute window?}
    C -- Yes --> D[Consume a permit, continue]
    C -- No --> E[429 Too many requests. Please try again later.]
    D --> F[Window ends, permits replenished to 100]
```
