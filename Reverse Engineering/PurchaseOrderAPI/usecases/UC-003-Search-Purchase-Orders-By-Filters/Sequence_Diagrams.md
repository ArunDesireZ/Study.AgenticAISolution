# NationalBuying-Svc-PurchaseOrder - UC-003 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-003: Search Purchase Orders By Filters

### Diagram UC-003.1: Successful search (GET /api/v1/purchase-orders)

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Auth as OAuth2 Introspection
    participant Ctl as PurchaseOrdersController.SearchPurchaseOrders
    participant Log as ILogs
    participant Svc as PurchaseOrderService.SearchPurchaseOrdersAsync
    participant Repo as PurchaseOrderRepository.GetAllPurchaseOrdersAsync
    participant DB as usp_GetFilteredPurchaseOrders

    Client->>Auth: GET /api/v1/purchase-orders?filters (Bearer token)
    Auth-->>Ctl: token active
    Ctl->>Log: LogInformationAsync(Starting Purchase Order Search Operation)
    Ctl->>Svc: SearchPurchaseOrdersAsync(PurchaseOrderSearchDto)
    Svc->>Log: LogInformationAsync (start)
    Svc->>Repo: GetAllPurchaseOrdersAsync(request)
    Repo->>DB: EXEC with 11 inputs and @outResult OUTPUT
    DB-->>Repo: rows
    Repo-->>Svc: Result.Success(list)
    Svc->>Log: LogInformationAsync (completed)
    Svc-->>Ctl: Result.Success(list)
    Ctl->>Log: LogInformationAsync(Completed Purchase Order Search Operation)
    Ctl-->>Client: 200 CommonResponseDto(list)
```

---

### Diagram UC-003.2: Error paths

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    Client->>Ctl: GET /api/v1/purchase-orders?filters
    alt no Bearer token
        Ctl-->>Client: 401 (UC-010)
    else search returns nothing
        Ctl->>Svc: SearchPurchaseOrdersAsync
        Svc->>Repo: GetAllPurchaseOrdersAsync
        Repo-->>Svc: Failure 204 (UC-005)
        Svc-->>Ctl: Failure
        Ctl-->>Client: 204
    end
```

---

### Diagram UC-003.3: Filter decision logic

```mermaid
flowchart TD
    A[Query string bound to PurchaseOrderSearchDto] --> B[Pass 9 filters + offset + limit to stored procedure]
    B --> C{Each filter null?}
    C -- Yes --> D[Ignore filter]
    C -- No --> E[Apply filter with AND]
    D --> F[Group by PO header]
    E --> F
    F --> G[Order by PO number]
    G --> H[OFFSET / FETCH page]
```
