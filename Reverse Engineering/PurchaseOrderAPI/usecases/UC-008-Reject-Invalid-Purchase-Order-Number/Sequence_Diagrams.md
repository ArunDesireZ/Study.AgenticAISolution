# NationalBuying-Svc-PurchaseOrder - UC-008 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-008: Reject Invalid Purchase Order Number

### Diagram UC-008.1: Number rejected (GET /api/v1/purchase-orders/{poNumber})

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Auth as OAuth2 Introspection
    participant Ctl as PurchaseOrdersController.GetPurchaseOrder

    Client->>Auth: GET /api/v1/purchase-orders/0 (Bearer token)
    Auth-->>Ctl: token active
    Ctl->>Ctl: poNumber less than or equal to 0
    Ctl-->>Client: 400 BadRequest(CreateError(Invalid purchase order number., [INVALID_PO_NUMBER], 400))
```

---

### Diagram UC-008.2: Error path - non-integer route value

```mermaid
sequenceDiagram
    actor Client
    participant MVC as ASP.NET model binding
    participant Ctl as PurchaseOrdersController
    Client->>MVC: GET /api/v1/purchase-orders/abc
    MVC-->>Client: 400 automatic model validation
    Note over Ctl: action not executed
```

---

### Diagram UC-008.3: Decision logic

```mermaid
flowchart TD
    A[poNumber bound as int] --> B{Binding succeeded?}
    B -- No --> E1[400 framework validation]
    B -- Yes --> C{poNumber 0 or less?}
    C -- Yes --> E2[400 INVALID_PO_NUMBER]
    C -- No --> D[Continue to UC-007 or UC-009]
```
