# NationalBuying-Svc-PurchaseOrder - UC-009 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-009: Report Purchase Order Not Found

### Diagram UC-009.1: Unknown number (GET /api/v1/purchase-orders/{poNumber})

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Ctl as PurchaseOrdersController.GetPurchaseOrder
    participant Log as ILogs
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetPurchaseOrderFullDetails

    Client->>Ctl: GET /api/v1/purchase-orders/99999999
    Ctl->>Log: LogInformationAsync(Starting single purchase order retrieval)
    Ctl->>Svc: GetPurchaseOrderAsync(dto)
    Svc->>Repo: GetPurchaseOrderByPONumberAsync(dto)
    Repo->>DB: EXEC (@poNumber, @outResult OUTPUT)
    DB-->>Repo: empty result sets, @outResult 50002
    Repo->>Log: LogInformation(Stored procedure returned outResult: 50002)
    Repo->>Repo: hasData is false
    Repo-->>Svc: Result.Failure(Purchase order not found, Purchase order not found, 204)
    Svc-->>Ctl: Result.Failure
    Ctl->>Log: LogErrorAsync(Purchase order not found, poNumber)
    Ctl-->>Client: 204 No Content
```

---

### Diagram UC-009.2: Error path - success without data

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    Client->>Ctl: GET /api/v1/purchase-orders/12345
    Ctl->>Svc: GetPurchaseOrderAsync
    Svc-->>Ctl: Result.Success with Data null
    Ctl->>Ctl: Data is null treated as not found
    Ctl-->>Client: result.StatusCode with error body
```

---

### Diagram UC-009.3: Decision logic

```mermaid
flowchart TD
    A[Four result sets read] --> B{Header or memo or payment or any item?}
    B -- Yes --> C[Success, UC-007]
    B -- No --> D[Failure 204 Purchase order not found]
    D --> E{Controller: IsSuccess false or Data null?}
    E -- Yes --> F[LogError Purchase order not found, StatusCode 204]
```
