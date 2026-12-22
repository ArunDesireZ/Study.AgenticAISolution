# NationalBuying-Svc-PurchaseOrder - UC-006 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-006: Summarize Purchase Order In Search Results

### Diagram UC-006.1: Building summaries inside the search

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders

    Client->>Repo: search (via controller and service)
    Repo->>DB: EXEC with filters and paging
    DB->>DB: LEFT JOIN items, Buyers, Vendors, SourceCompanies, Locations
    DB->>DB: GROUP BY header: SUM(QtyReceived*UnitCost), COUNT, SUM(QtyReceived)
    DB->>DB: single line gives ItemNumber and BrandDescription, else NULL and ItemHyperLink 1
    DB-->>Repo: one PurchaseOrderDto row per header
    Repo-->>Client: Result.Success(list) mapped to 200
```

---

### Diagram UC-006.2: Error path

```mermaid
sequenceDiagram
    actor Client
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    Client->>Repo: search with no matching header
    Repo->>DB: EXEC
    DB-->>Repo: 0 rows
    Repo-->>Client: Failure 204 (UC-005)
```

---

### Diagram UC-006.3: Item summary decision logic

```mermaid
flowchart TD
    A[Matching header] --> B{Number of item lines}
    B -- 0 --> C[ItemCount 0, totals NULL, ItemHyperLink false]
    B -- 1 --> D[ItemNumber and BrandDescription from the line, ItemHyperLink false]
    B -- 2 or more --> E[ItemNumber and BrandDescription NULL, ItemHyperLink true]
    C --> F[Return row]
    D --> F
    E --> F
```
