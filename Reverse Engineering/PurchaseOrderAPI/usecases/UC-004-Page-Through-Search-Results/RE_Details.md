# NationalBuying-Svc-PurchaseOrder - UC-004 Page Through Search Results - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: DTO metadata from `Costco.NationalApp.Dtos.dll` v1.0.21 (`src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`). `PurchaseOrderService.cs` is not in the workspace (see UC-003).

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
Api            PurchaseOrdersController.SearchPurchaseOrders (query inOffset / inLimit)
Dtos           Pagination (InOffset, InLimit) <- PurchaseOrderSearchDto
Infrastructure PurchaseOrderRepository.GetAllPurchaseOrdersAsync (:137-:138)
Database       usp_GetFilteredPurchaseOrders (validation, cap, OFFSET/FETCH)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `Pagination` | Base class holding `InOffset`, `InLimit` | `Costco.NationalApp.Dtos` v1.0.21 (`Costco.NationalApp.Dtos.DTOs.Common`) |
| `PurchaseOrderRepository.GetAllPurchaseOrdersAsync` | Passes `request?.InOffset`, `request?.InLimit` | [PurchaseOrderRepository.cs#L137-L138](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L137-L138) |
| `usp_GetFilteredPurchaseOrders` | Validation and paging | [DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887) |

---

## API Endpoint Details

### Endpoint 1: UC-004 Search Purchase Orders (paging parameters)

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders` ([PurchaseOrdersController.cs#L79](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L79))  
**Name:** "Search Purchase Orders based on specified filters"  
**Auth:** `[Authorize]` unless `BYPASS_AUTH` ([L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28))  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L104)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |

#### Request Body Schema

```
GET /api/v1/purchase-orders?inOffset=20&inLimit=10
```

#### Request Body Model

`PurchaseOrderSearchDto` (see UC-003 for the complete table); paging members below.

#### Response Body Schema (Success)

Same as UC-003 (list of `PurchaseOrderDto`).

#### Response Model

`CommonResponseDto<List<PurchaseOrderDto>>`.

#### Processing Flow

1. Bind `inOffset` / `inLimit` into the DTO (defaults 0 / 10).
2. Repository passes them as `@inOffset` / `@inLimit` ([PurchaseOrderRepository.cs#L137-L138](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L137-L138)).
3. The procedure validates, caps and pages.

---

## Request/Response Payload Schemas

### `Pagination` (assembly `Costco.NationalApp.Dtos` v1.0.21, namespace `Costco.NationalApp.Dtos.DTOs.Common`, abstract base of `PurchaseOrderSearchDto` and `PurchaseOrderDetailsRequestDto`)

| Property | .NET Type | Nullable | Query name | Binding | Validation | Default (as instantiated through the derived DTO) | Mapped SP parameter |
|---|---|---|---|---|---|---|---|
| `InOffset` | `int` | no | `inOffset` | `[FromQuery]` | none (range enforced in the procedure) | `0` | `@inOffset INT = 0` |
| `InLimit` | `int` | no | `inLimit` | `[FromQuery]` | none (range enforced in the procedure) | `10` (set by `PurchaseOrderSearchDto` and `PurchaseOrderDetailsRequestDto`) | `@inLimit INT = 50` |

### `PurchaseOrderSearchDto` paging members (full table in UC-003)

`InOffset` and `InLimit` are inherited; all other members are filters.

### `PurchaseOrderDto` (response element; full table in UC-003)

Note: the procedure result column `TotalCount` (`COUNT(1) OVER()`) has no property in `PurchaseOrderDto` and is therefore discarded by Dapper.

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

`dbo.usp_GetFilteredPurchaseOrders` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)); tables as in UC-003 (read only).

Paging logic in the procedure:

```sql
IF @inOffset < 0 THROW 50000, '@inOffset must be >= 0.', 1;
IF @inLimit <= 0 THROW 50001, '@inLimit must be positive.', 1;
IF @inLimit > 5000 SET @inLimit = 5000;
...
ORDER BY PurchaseOrderNumber
OFFSET @inOffset ROWS FETCH NEXT @inLimit ROWS ONLY;
-- CATCH: SET @outResult = ERROR_NUMBER(); THROW;
```

#### Supporting Configuration Tables

Not applicable to paging.

---

## Code Call Flows

### Flow 1: UC-004 Page Through Search Results

```
GET /api/v1/purchase-orders?inOffset=&inLimit=
  -> model binding: Pagination.InOffset / InLimit ([FromQuery])
  -> PurchaseOrdersController.SearchPurchaseOrders (:104) -> PurchaseOrderService -> PurchaseOrderRepository.GetAllPurchaseOrdersAsync (:122)
       -> parameters.Add("@inOffset", request?.InOffset) (:137), parameters.Add("@inLimit", request?.InLimit) (:138)
       -> QueryMultiple(usp_GetFilteredPurchaseOrders) (:66)
            -> THROW 50000 / 50001 -> SqlException (not caught in the repository)
```

**Key Code Locations:** [PurchaseOrderRepository.cs#L137-L138](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L137-L138).

---

## Processing Workflows

### Workflow 1: UC-004 Page Through Search Results

1. Bind paging values (defaults 0 and 10).
2. Pass to the procedure.
3. Procedure validates, caps the limit, orders and pages.
4. Rows (without `TotalCount`) are returned; zero rows leads to UC-005.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-004 BR-1: Defaults 0 / 10 come from the DTO, not the procedure
Defaults read from the instantiated DTOs (`InOffset=0`, `InLimit=10`); the repository always passes non-null integers ([PurchaseOrderRepository.cs#L137-L138](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L137-L138)).

### UC-004 BR-2: Offset must be >= 0
Error 50000 ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

### UC-004 BR-3: Limit must be positive
Error 50001 ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

### UC-004 BR-4: Limit capped at 5000
`IF @inLimit > 5000 SET @inLimit = 5000` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

---

## Error Handling & Exception Scenarios

### Error Response Format

SQL errors are not converted to `Result.Failure`; they propagate as exceptions ([PurchaseOrderRepository.cs#L122-L153](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L122-L153) has no `try/catch`). Handling: `ExceptionHandlingMiddleware` ([ProgramExtensions.cs#L71](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L71)); response shape Not determined from source.

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-004 | `inOffset < 0` | exception via middleware | DB document |
| UC-004 | `inLimit <= 0` | exception via middleware | DB document |
| UC-004 | Non-integer paging value | 400 | `[ApiController]` model validation |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Not determined from source.

---

## Performance Considerations

### Database Query Optimization

`OFFSET/FETCH` over an aggregated, ordered CTE; large offsets cost proportionally. Cap 5000 rows per call.

### API Response Times

Not determined from source.

### Scalability Notes

Deep paging is not keyset-based; cost grows with offset.

---

## Mermaid Sequence Diagrams

### UC-004 Page Through Search Results - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    Client->>Ctl: GET ...?inOffset=20&inLimit=10
    Ctl->>Repo: via service
    Repo->>DB: @inOffset=20, @inLimit=10
    DB-->>Repo: page rows
    Repo-->>Ctl: Result.Success
    Ctl-->>Client: 200
```

### UC-004 Page Through Search Results - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    participant MW as ExceptionHandlingMiddleware
    Client->>Repo: ...?inLimit=0 (via controller and service)
    Repo->>DB: EXEC
    DB-->>Repo: THROW 50001
    Repo-->>MW: SqlException
    MW-->>Client: error response
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-004 - `Costco.Merch.Foundation.ExceptionHandling`: HTTP status/body for SqlException 50000/50001.
2. **[TODO:VERIFY]** UC-004 - `PurchaseOrderService.cs` (missing): whether the service validates paging before calling the repository.
3. **[TODO:VERIFY]** UC-004 - `Costco.NationalApp.Dtos`: whether `TotalCount` should be exposed.
4. **[TODO:VERIFY]** UC-004 - default page size 10 (DTO) vs 50 (procedure).
