# NationalBuying-Svc-PurchaseOrder - UC-006 Summarize Purchase Order In Search Results - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: DTO metadata from `Costco.NationalApp.Dtos.dll` v1.0.21 (`src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`); procedure and table definitions from the [database document](../../docs/NationalApp_Dev_Master_DB-Database-Document.md).

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [API Endpoint Details](#api-endpoint-details)
3. [Request/Response Payload Schemas](#requestresponse-payload-schemas)
4. [Database Schema & Tables](#database-schema--tables)
5. [Code Call Flows](#code-call-flows)
6. [Processing Workflows](#processing-workflows)
7. [Eligibility Rules & Business Logic](#eligibility-rules--business-logic)
8. [Error Handling & Exception Scenarios](#error-handling--exception-scenarios)
9. [Performance Considerations](#performance-considerations)
10. [Mermaid Sequence Diagrams](#mermaid-sequence-diagrams)
11. [Open Implementation Questions](#open-implementation-questions)

---

## Architecture Overview

### Service Architecture

```
Database       usp_GetFilteredPurchaseOrders: CTE PurchaseOrdersCTE (aggregation) -> PurchaseOrderDto columns
Infrastructure PurchaseOrderRepository.FetchPurchaseOrderData -> multi.Read<PurchaseOrderDto>().ToList()   (:64-:71)
Dtos           PurchaseOrderDto (response element)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `usp_GetFilteredPurchaseOrders` CTE | Aggregates and projects the summary | [DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887) |
| `PurchaseOrderRepository.FetchPurchaseOrderData` | Dapper mapping by column name | [PurchaseOrderRepository.cs#L64-L72](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L64-L72) |
| `PurchaseOrderDto` | Response element | `Costco.NationalApp.Dtos` v1.0.21 |

---

## API Endpoint Details

### Endpoint 1: UC-006 Search Purchase Orders (summary content)

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders` ([PurchaseOrdersController.cs#L79](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L79))  
**Name:** "Search Purchase Orders based on specified filters"  
**Auth:** `[Authorize]` unless `BYPASS_AUTH`  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L104)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |

#### Request Body Schema

```
GET /api/v1/purchase-orders?buyerId=42
```

#### Request Body Model

`PurchaseOrderSearchDto` (full table in UC-003).

#### Response Body Schema (Success)

```json
{
  "success": true,
  "message": "Completed Purchase Order Search Operation",
  "data": [
    { "purchaseOrderId": 1, "purchaseOrderNumber": 1001, "totalCost": 300.0, "itemCount": 3, "itemNumber": null, "quantity": 30, "brandDescription": null, "itemHyperLink": true },
    { "purchaseOrderId": 2, "purchaseOrderNumber": 1002, "totalCost": 50.0, "itemCount": 1, "itemNumber": 555, "quantity": 5, "brandDescription": "Brand X", "itemHyperLink": false }
  ],
  "errors": [],
  "statuscode": 200,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
Illustrative values; member names from `JsonPropertyName` attributes.

#### Response Model (`CommonResponseDto<List<PurchaseOrderDto>>`)

See Payload Schemas.

#### Processing Flow

1. Procedure builds `PurchaseOrdersCTE` with the aggregates.
2. Dapper maps each column to the property of the same name (case-insensitive).
3. Repository returns the list.

---

## Request/Response Payload Schemas

### `PurchaseOrderDto` (assembly `Costco.NationalApp.Dtos` v1.0.21, namespace `Costco.NationalApp.Dtos.DTOs.PurchaseOrder`)

| Property | .NET Type | Nullable | JSON name | Validation (message) | Default | Mapped stored-procedure column / expression |
|---|---|---|---|---|---|---|
| `PurchaseOrderId` | `int` | no | `purchaseOrderId` | `[Key]`, `[Required]` ("Purchase order ID is required.") | `0` | `purchaseOrderId = poh.PurchaseOrderId` |
| `PurchaseOrderNumber` | `int` | no | `purchaseOrderNumber` | `[Required]` ("Purchase order number is required.") | `0` | `PurchaseOrderNumber = poh.PONumber` |
| `PONumberMaster` | `int?` | yes | `poNumberMaster` | none | `null` | `PONumberMaster = poh.PONumberMaster` |
| `PODescription` | `string?` | yes (annotated) | `poDescription` | `[Required]` ("PO description is required."), `[StringLength(255)]` ("PO description cannot exceed 255 characters.") | `""` | `PODescription = poh.Description` |
| `TotalCost` | `decimal?` | yes | `totalCost` | `[Range(0, 9999999999.99)]` | `null` | `SUM(poid.QtyReceived * poid.UnitCost)` |
| `ItemCount` | `int?` | yes | `itemCount` | none | `null` | `COUNT(poid.PurchaseOrderId)` |
| `ItemNumber` | `int?` | yes | `itemNumber` | none | `null` | `CASE WHEN COUNT(...) > 1 THEN NULL ELSE MAX(poid.CostcoItemNumber) END` |
| `Quantity` | `int?` | yes | `quantity` | none | `null` | `SUM(poid.QtyReceived)` |
| `POPeriod` | `short?` | yes | `poPeriod` | none | `null` | `POPeriod = poh.POPeriod` |
| `POYear` | `short?` | yes | `poYear` | none | `null` | `POYear = poh.POYear` |
| `BoxNumber` | `string` | nullable-oblivious | `boxNumber` | `[StringLength(20)]` ("Box number cannot exceed 20 characters.") | `null` | `BoxNumber = poh.BoxNumber` |
| `PaidStatus` | `string` | nullable-oblivious | `paidStatus` | `[StringLength(1)]` ("Paid status must be a single character.") | `null` | `PaidStatus = poh.PaidStatus` |
| `Buyer` | `string` | nullable-oblivious | `buyer` | none | `null` | `Buyer = b.BuyerName` |
| `Vendor` | `string` | nullable-oblivious | `vendor` | none | `null` | `Vendor = v.VendorName` |
| `SourceCompany` | `string` | nullable-oblivious | `sourceCompany` | none | `null` | `SourceCompany = sc.SourceCompanyName` |
| `Depot` | `short?` | yes | `depot` | none | `null` | `Depot = l.LocationNumber` |
| `ItemHyperLink` | `bool` | no | `itemHyperLink` | none | `false` | `CASE WHEN COUNT(...) > 1 THEN CAST(1 AS BIT) ELSE CAST(0 AS BIT) END` |
| `BrandDescription` | `string` | nullable-oblivious | `brandDescription` | none | `null` | `CASE WHEN COUNT(...) > 1 THEN NULL ELSE MAX(poid.ItemDescription) END` |
| `CreatedUser` | `string?` | yes (annotated) | `createdUser` | `[Required]` ("Created user is required."), `[StringLength(255)]` ("Created user cannot exceed 255 characters.") | `""` | `CreatedUser = poh.CreatedByUser` |
| `CreatedDate` | `DateTime` | no | `createdDate` | `[Required]` ("Created date is required.") | `0001-01-01` | `CreatedDate = poh.CreatedUtc` |
| `ModifiedUser` | `string` | nullable-oblivious | `modifiedUser` | `[StringLength(255)]` ("Modified user cannot exceed 255 characters.") | `null` | `ModifiedUser = poh.UpdatedByUser` |
| `ModifiedDate` | `DateTime?` | yes | `modifiedDate` | none | `null` | `ModifiedDate = poh.UpdatedUtc` |

Result column without a DTO property: `TotalCount` (`COUNT(1) OVER()`).

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

---

## Database Schema & Tables

### dbo Schema - Key Objects

#### Stored procedure `dbo.usp_GetFilteredPurchaseOrders` (CTE projection) ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887))

| Table | Operation | Purpose |
|---|---|---|
| `dbo.PurchaseOrderHeaders` | Read | Header attributes |
| `dbo.PurchaseOrderItemDetails` | Read (LEFT JOIN) | Aggregates |
| `dbo.Buyers`, `dbo.Vendors`, `dbo.SourceCompanies`, `dbo.Locations` | Read (LEFT JOIN) | Names / depot number |

#### dbo.PurchaseOrderHeaders - PK `PurchaseOrderId` ([DB document#L218](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L218))

| Column | Data Type | Nullable | Description | Use Case Relevance |
|---|---|---|---|---|
| PurchaseOrderId | int | NO | PK | `purchaseOrderId` |
| PONumber | int | NO | PO number | `PurchaseOrderNumber` |
| PONumberMaster | int | YES | Master PO | `PONumberMaster` |
| Description | varchar(255) | NO | Description (default `''`) | `PODescription` |
| POPeriod, POYear | smallint | YES | Period, year | `POPeriod`, `POYear` |
| BoxNumber | varchar(20) | YES | Box | `BoxNumber` |
| PaidStatus | char(1) | YES | Paid status (default 'A') | `PaidStatus` |
| CreatedByUser, UpdatedByUser | varchar(255) | NO | Audit user | `CreatedUser`, `ModifiedUser` |
| CreatedUtc, UpdatedUtc | datetime2 | NO | Audit time | `CreatedDate`, `ModifiedDate` |

#### dbo.PurchaseOrderItemDetails - PK `POItemDetailsId` ([DB document#L272](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L272))

| Column | Data Type | Nullable | Description | Use Case Relevance |
|---|---|---|---|---|
| PurchaseOrderId | int | NO | FK to header | `ItemCount` |
| CostcoItemNumber | int | YES | Item number | `ItemNumber` |
| ItemDescription | varchar(255) | YES | Item description | `BrandDescription` |
| QtyReceived | int | NO | Quantity received | `Quantity`, `TotalCost` |
| UnitCost | decimal | NO | Unit cost | `TotalCost` |

#### Supporting Configuration Tables

| Table | Column | Data Type | Maps to |
|---|---|---|---|
| `dbo.Buyers` | BuyerName | varchar(255) NOT NULL | `Buyer` |
| `dbo.Vendors` | VendorName | varchar(255) NOT NULL | `Vendor` |
| `dbo.SourceCompanies` | SourceCompanyName | varchar(255) NOT NULL | `SourceCompany` |
| `dbo.Locations` | LocationNumber | int NOT NULL | `Depot` |

---

## Code Call Flows

### Flow 1: UC-006 Summarize Purchase Order In Search Results

```
PurchaseOrderRepository.GetAllPurchaseOrdersAsync (:122)
  -> FetchPurchaseOrderData (:64)
       -> connection.QueryMultiple("usp_GetFilteredPurchaseOrders", parameters, StoredProcedure) (:66-:69)
       -> multi.Read<PurchaseOrderDto>().ToList() (:71)
```

**Key Code Locations:** [PurchaseOrderRepository.cs#L64](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L64).

---

## Processing Workflows

### Workflow 1: UC-006 Summarize Purchase Order In Search Results

1. Procedure aggregates item lines per header.
2. Procedure projects the summary columns.
3. Dapper maps columns to `PurchaseOrderDto`.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-006 BR-1: TotalCost = SUM(QtyReceived x UnitCost)
[DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887).

### UC-006 BR-2: Quantity = SUM(QtyReceived); ItemCount = COUNT of lines
[DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887).

### UC-006 BR-3: ItemNumber / BrandDescription only for single-line orders
`CASE WHEN COUNT(...) > 1 THEN NULL ELSE MAX(...)` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

### UC-006 BR-4: ItemHyperLink = 1 when more than one line
[DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887).

### UC-006 BR-5: Reference data via LEFT JOIN, so missing references yield NULL names
[DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887).

---

## Error Handling & Exception Scenarios

### Error Response Format

See UC-003 and UC-005.

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-006 | Header without item lines | summary with `ItemCount = 0` and NULL totals | DB document |
| UC-006 | No headers match | 204 | UC-005 |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Not determined from source.

---

## Performance Considerations

### Database Query Optimization

`GROUP BY` over 12 header and reference columns per page; the aggregate is computed for all matches before `OFFSET/FETCH`.

### API Response Times

Not determined from source.

### Scalability Notes

Read-only.

---

## Mermaid Sequence Diagrams

### UC-006 Summarize Purchase Order In Search Results - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    Client->>Repo: search (via controller and service)
    Repo->>DB: EXEC
    DB->>DB: group lines per header, compute totals and flags
    DB-->>Repo: PurchaseOrderDto rows
    Repo-->>Client: Result.Success(list)
```

### UC-006 Summarize Purchase Order In Search Results - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    Client->>Repo: search with no matching header
    Repo->>DB: EXEC
    DB-->>Repo: 0 rows
    Repo-->>Client: Failure 204
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-006 - `PurchaseOrderDto.Depot` (`short?`) versus `Locations.LocationNumber` (`int`).
2. **[TODO:VERIFY]** UC-006 - stored procedure: totals for filtered lines and for headers with no lines.
3. **[TODO:VERIFY]** UC-006 - `TotalCost` range attribute versus unbounded decimal sums.
