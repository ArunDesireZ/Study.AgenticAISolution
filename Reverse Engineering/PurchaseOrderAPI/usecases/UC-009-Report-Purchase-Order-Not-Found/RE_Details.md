# NationalBuying-Svc-PurchaseOrder - UC-009 Report Purchase Order Not Found - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: DTO metadata from `Costco.NationalApp.Dtos.dll` v1.0.21 and `Costco.Merch.Foundation.ExceptionHandling.dll` (`src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`). `PurchaseOrderService.cs` is not in the workspace.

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
Database       usp_GetPurchaseOrderFullDetails -> empty sets, @outResult = 50002
Infrastructure PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync -> Result.Failure(204)   (:199)
Application    PurchaseOrderService.GetPurchaseOrderAsync                                        (pass-through)
Api            PurchaseOrdersController.GetPurchaseOrder -> LogErrorAsync + StatusCode(204, ...) (:203-:207)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync` | `hasData` check and `Failure(..., 204)` | [PurchaseOrderRepository.cs#L189-L199](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L189-L199) |
| `ErrorKeys.PurchaseOrderNotFound` | "Purchase order not found" | [ErrorKeys.cs#L44](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs#L44) |
| `PurchaseOrdersController.GetPurchaseOrder` | Log and failure mapping | [PurchaseOrdersController.cs#L203-L207](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203-L207) |
| `PurchaseOrderConstant.PurchaseOrderNotFoundMessage` | Log message "Purchase order not found" | [PurchaseOrderConstant.cs#L88](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L88) |

---

## API Endpoint Details

### Endpoint 1: UC-009 Get a purchase order by number (not-found branch)

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders/{poNumber}` ([PurchaseOrdersController.cs#L171](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L171))  
**Name:** "Get a purchase order by number"  
**Auth:** `[Authorize]` unless `BYPASS_AUTH` ([L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28))  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |

#### Request Body Schema

```
GET /api/v1/purchase-orders/99999999
```

#### Request Body Model

Route parameter `int poNumber`; internal `PurchaseOrderDetailsRequestDto` (see Payload Schemas).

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
Built by [PurchaseOrdersController.cs#L206](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L206); a 204 response carries no body, so this JSON is expected not to reach the caller. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:observed body for 204]

#### Response Model (`CommonResponseDto<object>`)

See Payload Schemas. Declared statuses include 404 ([L184](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L184)) and 204 ([L185](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L185)); the implementation returns the result's status (204).

#### Processing Flow

1. Repository: `hasData` false -> `Failure(PurchaseOrderNotFound, PurchaseOrderNotFound, 204)` ([PurchaseOrderRepository.cs#L199](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L199)).
2. Service returns the failure (`PurchaseOrderService.cs:37`, call graph).
3. Controller: `!result.IsSuccess || result.Data == null` ([L203](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203)), `LogErrorAsync("Purchase order not found", { poNumber })` ([L205](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L205)), `StatusCode(result.StatusCode, CreateError(...))` ([L206](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L206)).

---

## Request/Response Payload Schemas

### `PurchaseOrderDetailsRequestDto` (assembly `Costco.NationalApp.Dtos` v1.0.21, namespace `...DTOs.PurchaseOrder`, base `Pagination`)

| Property | .NET Type | Nullable | Name | Binding | Validation | Default | Mapped to |
|---|---|---|---|---|---|---|---|
| `PurchaseOrderNumber` | `int` | no | route/JSON `poNumber` | `[FromRoute(Name = "poNumber")]` | none | `0` | `@poNumber INT` |
| `InOffset` | `int` | no | query `inOffset` | `[FromQuery]` | none | `0` | not passed to the database |
| `InLimit` | `int` | no | query `inLimit` | `[FromQuery]` | none | `10` (controller sets `1`) | not passed to the database |

### `PurchaseOrderDetailsDto` (type of `Result<T>.Data`; null on failure)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Header` | `PurchaseOrderHeaderDto` | no | `header` | none | new instance |
| `Memo` | `PurchaseOrderMemoDto?` | yes | `memo` | none | `null` |
| `Payment` | `PurchaseOrderPaymentDto?` | yes | `payment` | none | `null` |
| `Items` | `List<PurchaseOrderItemDto>` | no | `items` | none | empty list |

Member DTO columns: see UC-007.

### `Result<T>` ([Result.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs#L7-L37))

| Property | .NET Type | Setter | Default | Failure value |
|---|---|---|---|---|
| `IsSuccess` | `bool` | private | `false` | `false` |
| `Data` | `T?` | private | `default` | `default` |
| `ErrorMessage` | `string` | private | `""` | "Purchase order not found" |
| `ErrorCode` | `string` | private | `""` | "Purchase order not found" |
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

---

## Database Schema & Tables

### dbo Schema - Key Objects

#### Stored procedure `dbo.usp_GetPurchaseOrderFullDetails` ([DB document#L3397](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L3397))

Parameters `@poNumber INT`, `@outResult INT OUTPUT`. For an unknown PO number: `SELECT @PurchaseOrderId = PurchaseOrderId FROM dbo.PurchaseOrderHeaders WHERE PONumber = @poNumber` yields NULL, `@outResult = 50002` is set (the `THROW` is commented out), and the four SELECTs return no rows.

| Table | Operation | Purpose |
|---|---|---|
| `dbo.PurchaseOrderHeaders` | Read | PO lookup by `PONumber` (int, NOT NULL) |
| `dbo.PurchaseOrderMemos`, `dbo.PurchaseOrderPayments`, `dbo.PurchaseOrderItemDetails` | Read | Empty for the missing PO |

#### Supporting Configuration Tables

Not applicable.

---

## Code Call Flows

### Flow 1: UC-009 Report Purchase Order Not Found

```
GET /api/v1/purchase-orders/{poNumber}
  -> PurchaseOrdersController.GetPurchaseOrder (:186) -> LogInformationAsync (:200)
       -> PurchaseOrderService.GetPurchaseOrderAsync (:37, call graph)
            -> PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync (:172)
                 -> FetchPurchaseOrderDataByPONumber (:181 -> :91): all sets empty
                 -> parameters.Get<int>("@outResult") = 50002 (:183); LogInformation (:186)
                 -> hasData = false (:189) -> Result.Failure(..., 204) (:199)
       -> LogErrorAsync("Purchase order not found") (:205) -> StatusCode(204, ...) (:206)
```

**Key Code Locations:** [PurchaseOrderRepository.cs#L189-L199](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L189-L199), [PurchaseOrdersController.cs#L203-L207](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203-L207); unit test `SearchPurchaseOrders_ReturnsError_WhenServiceFails` (search analogue) at [callgraph.json#L250](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L250).

---

## Processing Workflows

### Workflow 1: UC-009 Report Purchase Order Not Found

1. Controller logs the start and calls the service.
2. Repository runs the procedure; sets are empty, `@outResult = 50002` is logged.
3. Repository returns the 204 failure.
4. Controller logs the error and returns 204.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-009 BR-1: Not found when all four segments are empty
[PurchaseOrderRepository.cs#L189](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L189).

### UC-009 BR-2: Failure status is 204, message and code are "Purchase order not found"
[PurchaseOrderRepository.cs#L199](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L199); [ErrorKeys.cs#L44](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs#L44).

### UC-009 BR-3: Success with null data is also not found
`!result.IsSuccess || result.Data == null` ([PurchaseOrdersController.cs#L203](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203)).

### UC-009 BR-4: Output code 50002 is logged, not returned
[PurchaseOrderRepository.cs#L183-L187](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L183-L187); [DB document#L3397](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L3397).

---

## Error Handling & Exception Scenarios

### Error Response Format

`StatusCode(result.StatusCode, ApiResponseHelper.CreateError<object>(result.ErrorMessage, new List<string>{ result.ErrorCode }, result.StatusCode))` ([PurchaseOrdersController.cs#L206](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L206)).

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-009 | Unknown PO number | 204 | [PurchaseOrderRepository.cs#L199](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L199) |
| UC-009 | Success with null data | `result.StatusCode` | [PurchaseOrdersController.cs#L203-L207](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203-L207) |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Connection timeout 30 s ([appsettings.json#L3](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L3)).

---

## Performance Considerations

### Database Query Optimization

A single indexed-or-scanned lookup of `PONumber` plus three empty selects; index coverage Not determined from source.

### API Response Times

Not determined from source.

### Scalability Notes

Read-only.

---

## Mermaid Sequence Diagrams

### UC-009 Report Purchase Order Not Found - Success Path (expected outcome of an unknown number)

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetPurchaseOrderFullDetails
    Client->>Ctl: GET /api/v1/purchase-orders/99999999
    Ctl->>Repo: via service
    Repo->>DB: EXEC
    DB-->>Repo: empty sets, @outResult 50002
    Repo-->>Ctl: Failure 204
    Ctl-->>Client: 204
```

### UC-009 Report Purchase Order Not Found - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    Client->>Ctl: GET /api/v1/purchase-orders/12345
    Ctl->>Svc: GetPurchaseOrderAsync
    Svc-->>Ctl: Success with Data null
    Ctl-->>Client: result.StatusCode with error body
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-009 - `PurchaseOrderService.cs` (missing): confirm failure pass-through.
2. **[TODO:VERIFY]** UC-009 - `PurchaseOrdersController.cs:184-185,206`: 404 and 204 are both declared, 204 is returned; confirm intent and body behaviour.
3. **[TODO:VERIFY]** UC-009 - `PurchaseOrderConstant.cs:89`: `PurchaseOrderNotFoundCode` unused.
4. **[TODO:VERIFY]** UC-009 - `PurchaseOrdersController.cs:205`: "Purchase order not found" is logged for all failures.
