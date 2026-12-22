# NationalBuying-Svc-PurchaseOrder - UC-004 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-004: Page Through Search Results

### Diagram UC-004.1: Valid page request

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders

    Client->>Ctl: GET /api/v1/purchase-orders?inOffset=20&inLimit=10
    Ctl->>Repo: via service, PurchaseOrderSearchDto(InOffset=20, InLimit=10)
    Repo->>DB: @inOffset=20, @inLimit=10
    DB->>DB: validate, cap limit at 5000
    DB-->>Repo: rows 21..30 ordered by PO number
    Repo-->>Ctl: Result.Success(list)
    Ctl-->>Client: 200 list
```

---

### Diagram UC-004.2: Invalid paging values

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    participant MW as ExceptionHandlingMiddleware
    alt inOffset or inLimit not an integer
        Client->>Ctl: GET ...?inLimit=abc
        Ctl-->>Client: 400 model validation
    else inOffset below 0 or inLimit 0 or less
        Client->>Ctl: GET ...?inLimit=0
        Ctl->>Repo: via service
        Repo->>DB: EXEC
        DB-->>Repo: THROW 50000 or 50001
        Repo-->>MW: SqlException propagates
        MW-->>Client: error response (mapping not visible)
    end
```

---

### Diagram UC-004.3: Paging decision logic

```mermaid
flowchart TD
    A[inOffset, inLimit from query or DTO defaults 0 and 10] --> B{inOffset below 0?}
    B -- Yes --> E1[THROW 50000]
    B -- No --> C{inLimit 0 or less?}
    C -- Yes --> E2[THROW 50001]
    C -- No --> D{inLimit above 5000?}
    D -- Yes --> D1[inLimit = 5000]
    D -- No --> F[Keep inLimit]
    D1 --> G[ORDER BY PO number OFFSET FETCH]
    F --> G
    G --> H{Any rows?}
    H -- Yes --> I[200 list, TotalCount not exposed]
    H -- No --> J[UC-005 no match]
```
