# NationalBuying-Svc-PurchaseOrder - UC-005 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-005: Report No Matching Purchase Orders

### Diagram UC-005.1: No match reported (GET /api/v1/purchase-orders)

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Ctl as PurchaseOrdersController.SearchPurchaseOrders
    participant Log as ILogs
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders

    Client->>Ctl: GET /api/v1/purchase-orders?poNumber=999999999
    Ctl->>Svc: SearchPurchaseOrdersAsync(dto)
    Svc->>Repo: GetAllPurchaseOrdersAsync(dto)
    Repo->>DB: EXEC
    DB-->>Repo: 0 rows
    Repo->>Repo: purchaseOrders.Any() is false
    Repo-->>Svc: Result.Failure(Purchase order not found, Purchase order not found, 204)
    Svc-->>Ctl: Result.Failure
    Ctl->>Log: LogErrorAsync(An error occurred while searching for Purchase Orders)
    Ctl-->>Client: 204 No Content
```

---

### Diagram UC-005.2: Error path - failure is the unhappy path of UC-003

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    Client->>Ctl: GET ...
    Ctl->>Svc: SearchPurchaseOrdersAsync
    Svc->>Repo: GetAllPurchaseOrdersAsync
    Repo-->>Svc: Success with empty list (test scenario)
    Svc-->>Ctl: Result.Failure (service converts empty to failure)
    Ctl-->>Client: failure status code
```

---

### Diagram UC-005.3: Decision logic

```mermaid
flowchart TD
    A[Procedure returns rows] --> B{Any rows?}
    B -- Yes --> C[Result.Success list, UC-003]
    B -- No --> D[Result.Failure 204 Purchase order not found]
    D --> E[Controller logs error]
    E --> F[StatusCode 204 with error envelope]
```
