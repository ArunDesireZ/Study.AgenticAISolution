# NationalBuying-Svc-PurchaseOrder - UC-005 Report No Matching Purchase Orders - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: DTO metadata from `Costco.NationalApp.Dtos.dll` v1.0.21 and `Costco.Merch.Foundation.ExceptionHandling.dll` (read from `src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`). `PurchaseOrderService.cs` is not in the workspace.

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
Infrastructure PurchaseOrderRepository.GetAllPurchaseOrdersAsync  -> Result.Failure(204)   (:149-:151)
Application    PurchaseOrderService.SearchPurchaseOrdersAsync       -> pass-through / empty list = failure
Api            PurchaseOrdersController.SearchPurchaseOrders        -> LogErrorAsync + StatusCode(204, ...)
Domain         ErrorKeys.PurchaseOrderNotFound, Result<T>
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `PurchaseOrderRepository.GetAllPurchaseOrdersAsync` | Converts empty list to `Failure(..., 204)` | [PurchaseOrderRepository.cs#L149-L151](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L149-L151) |
| `ErrorKeys.PurchaseOrderNotFound` | "Purchase order not found" | [ErrorKeys.cs#L44](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs#L44) |
| `Result<T>.Failure` | Failure factory | [Result.cs#L27](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs#L27) |
| `PurchaseOrdersController.SearchPurchaseOrders` | Logs and maps failure | [PurchaseOrdersController.cs#L127-L146](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L127-L146) |

---

## API Endpoint Details

### Endpoint 1: UC-005 Search Purchase Orders (no-match outcome)

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders`  
**Name:** "Search Purchase Orders based on specified filters"  
**Auth:** `[Authorize]` unless `BYPASS_AUTH`  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L127)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |

#### Request Body Schema

```
GET /api/v1/purchase-orders?poNumber=999999999
```

#### Request Body Model

`PurchaseOrderSearchDto` (full table in UC-003).

#### Response Body Schema (Failure)

```json
{
  "success": false,
  "message": "Purchase order not found",
  "data": null,
  "errors": [ "Purchase order not found" ],
  "statuscode": 204,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
Built by [PurchaseOrdersController.cs#L141-L144](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L141-L144); HTTP 204 responses carry no body, so the JSON is expected not to reach the caller. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:observed body for 204]

#### Response Model (`CommonResponseDto<object>`)

See Payload Schemas.

#### Processing Flow

1. Repository: `purchaseOrders.Any()` false -> `Failure(PurchaseOrderNotFound, PurchaseOrderNotFound, 204)` ([PurchaseOrderRepository.cs#L149-L151](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L149-L151)).
2. Service returns the failure (`PurchaseOrderService.cs:72`, `:116` in the call graph).
3. Controller: `!result.IsSuccess` ([L127](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L127)), `LogErrorAsync` ([L129-L139](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L129-L139)), `StatusCode(result.StatusCode, CreateError(...))` ([L141-L144](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L141-L144)).

---

## Request/Response Payload Schemas

### `Result<T>` ([Result.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs#L7-L37))

| Property | .NET Type | Setter | Default | Failure value |
|---|---|---|---|---|
| `IsSuccess` | `bool` | private | `false` | `false` |
| `Data` | `T?` | private | `default` | `default` |
| `ErrorMessage` | `string` | private | `""` | `"Purchase order not found"` |
| `ErrorCode` | `string` | private | `""` | `"Purchase order not found"` |
| `StatusCode` | `int` | private | `0` | `204` |

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

### Controller error log object ([PurchaseOrdersController.cs#L129-L139](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L129-L139))

| Member | Type | Value |
|---|---|---|
| `Operation` | `string` | "An error occurred while searching for Purchase Orders" |
| `ErrorDetails.Message` | `string` | `result.ErrorMessage` |
| `ErrorDetails.Code` | `string` | `result.ErrorCode` |
| `ErrorDetails.StatusCode` | `int` | `result.StatusCode` |
| `SearchParameters` | anonymous | `poNumber, masterPONumber, itemNumber, buyerId, vendorId, depotId, sourceCompanyId, poDescription, brandDescription` |

`PurchaseOrderSearchDto` columns: see UC-003 (same DTO is the input of the no-match search).

---

## Database Schema & Tables

### dbo Schema - Key Objects

`dbo.usp_GetFilteredPurchaseOrders` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)) returning zero rows; tables as in UC-003 (read only). No table is written.

#### Supporting Configuration Tables

Not applicable.

---

## Code Call Flows

### Flow 1: UC-005 Report No Matching Purchase Orders

```
GET /api/v1/purchase-orders?...
  -> PurchaseOrdersController.SearchPurchaseOrders (:104)
       -> PurchaseOrderService.SearchPurchaseOrdersAsync (:72, call graph)
            -> PurchaseOrderRepository.GetAllPurchaseOrdersAsync (:122)
                 -> FetchPurchaseOrderData (:64) -> 0 rows
                 -> parameters.Get<int>("@outResult") (:143); LogInformation if non-zero (:144-:146)
                 -> Result.Failure(PurchaseOrderNotFound, PurchaseOrderNotFound, 204) (:151)
       -> LogErrorAsync (:129) -> StatusCode(204, CreateError(...)) (:141)
```

**Key Code Locations:** [PurchaseOrderRepository.cs#L149](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L149); unit tests `SearchPurchaseOrdersAsync_ReturnsFailure_WhenRepositoryReturnsEmptyList` ([callgraph.json#L1151](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L1151)) and `SearchPurchaseOrders_ReturnsError_WhenServiceFails` ([callgraph.json#L250](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L250)).

---

## Processing Workflows

### Workflow 1: UC-005 Report No Matching Purchase Orders

1. Search executes with no matches.
2. Repository returns the 204 failure.
3. Service returns the failure.
4. Controller logs the error and returns 204.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-005 BR-1: No rows is a failure with status 204
[PurchaseOrderRepository.cs#L149-L151](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L149-L151).

### UC-005 BR-2: Message and code are both "Purchase order not found"
[ErrorKeys.cs#L44](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs#L44) used for both parameters.

### UC-005 BR-3: Controller returns the result's own status
[PurchaseOrdersController.cs#L141](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L141).

---

## Error Handling & Exception Scenarios

### Error Response Format

`CreateError<object>(result.ErrorMessage, new List<string>{ result.ErrorCode }, result.StatusCode)` ([L141-L144](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L141-L144)).

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-005 | Zero rows | 204 | [PurchaseOrderRepository.cs#L151](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L151) |
| UC-005 | Empty list from repository | failure (status Not determined from source) | unit test `...WhenRepositoryReturnsEmptyList` |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Not determined from source.

---

## Performance Considerations

### Database Query Optimization

The aggregate query is still executed in full; an empty result is detected in memory by `purchaseOrders.Any()`.

### API Response Times

Not determined from source.

### Scalability Notes

Read-only.

---

## Mermaid Sequence Diagrams

### UC-005 Report No Matching Purchase Orders - Success Path (expected outcome of an empty search)

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    Client->>Ctl: GET /api/v1/purchase-orders?poNumber=999999999
    Ctl->>Svc: SearchPurchaseOrdersAsync
    Svc->>Repo: GetAllPurchaseOrdersAsync
    Repo->>DB: EXEC
    DB-->>Repo: 0 rows
    Repo-->>Svc: Failure 204
    Svc-->>Ctl: Failure
    Ctl-->>Client: 204
```

### UC-005 Report No Matching Purchase Orders - Error Path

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
    Svc-->>Ctl: Failure (status Not determined from source)
    Ctl-->>Client: failure status
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-005 - `PurchaseOrderService.cs` (missing): message/status when converting an empty list.
2. **[TODO:VERIFY]** UC-005 - `PurchaseOrdersController.cs:141`: body actually sent with status 204.
3. **[TODO:VERIFY]** UC-005 - `PurchaseOrderConstant.cs:81,89`: `NoContentPurchaseOrderSearch` and `PurchaseOrderNotFoundCode` unused.
4. **[TODO:VERIFY]** UC-005 - XML doc (lines 53-55) says 200 with an empty list; implementation returns 204.
