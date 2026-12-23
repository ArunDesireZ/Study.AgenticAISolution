# NationalBuying-Svc-PurchaseOrder - UC-007 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-007: Retrieve Purchase Order Details

### Diagram UC-007.1: Purchase order found (GET /api/v1/purchase-orders/{poNumber})

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Ctl as PurchaseOrdersController.GetPurchaseOrder
    participant Log as ILogs
    participant Svc as PurchaseOrderService.GetPurchaseOrderAsync
    participant Repo as PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync
    participant DB as usp_GetPurchaseOrderFullDetails

    Client->>Ctl: GET /api/v1/purchase-orders/12345 (Bearer token)
    Ctl->>Ctl: poNumber greater than 0
    Ctl->>Ctl: PurchaseOrderDetailsRequestDto(PO number, InLimit 1, InOffset 0)
    Ctl->>Log: LogInformationAsync(Starting single purchase order retrieval)
    Ctl->>Svc: GetPurchaseOrderAsync(dto)
    Svc->>Log: LogInformationAsync (start)
    Svc->>Repo: GetPurchaseOrderByPONumberAsync(dto)
    Repo->>DB: EXEC (@poNumber, @outResult OUTPUT)
    DB-->>Repo: header, memo, payment, items (QueryMultiple)
    Repo->>Repo: hasData, missing segments replaced by empty DTOs
    Repo-->>Svc: Result.Success(PurchaseOrderDetailsDto)
    Svc->>Log: LogInformationAsync (completed)
    Svc-->>Ctl: Result.Success(details)
    Ctl->>Log: LogInformationAsync(Completed single purchase order retrieval)
    Ctl-->>Client: 200 Purchase order retrieval succeeded + details
```

---

### Diagram UC-007.2: Error paths (see UC-008 and UC-009)

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    Client->>Ctl: GET /api/v1/purchase-orders/{poNumber}
    alt poNumber 0 or less
        Ctl-->>Client: 400 INVALID_PO_NUMBER (UC-008)
    else not found
        Ctl->>Svc: GetPurchaseOrderAsync
        Svc-->>Ctl: Result.Failure 204
        Ctl-->>Client: 204 (UC-009)
    end
```

---

### Diagram UC-007.3: Assembly logic

```mermaid
flowchart TD
    A[Four result sets read] --> B{Header or memo or payment or any item?}
    B -- No --> F[Failure 204 Purchase order not found]
    B -- Yes --> C[Header = header or new empty]
    C --> D[Memo = memo or new empty]
    D --> E[Payment = payment or new empty, Items = items or empty list]
    E --> G[Result.Success details]
```
