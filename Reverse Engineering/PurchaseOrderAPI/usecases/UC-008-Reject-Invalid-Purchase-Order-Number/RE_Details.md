# NationalBuying-Svc-PurchaseOrder - UC-008 Reject Invalid Purchase Order Number - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: `PurchaseOrderDetailsRequestDto` and `CommonResponseDto<T>` metadata read from the built assemblies in `src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/` (`Costco.NationalApp.Dtos.dll` v1.0.21, `Costco.Merch.Foundation.ExceptionHandling.dll`).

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
Api  PurchaseOrdersController.GetPurchaseOrder  guard (poNumber <= 0)  <-- UC-008
     PurchaseOrderConstant.InvalidPoNumberMessage / InvalidPoNumberCode
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `PurchaseOrdersController.GetPurchaseOrder` | Guard and 400 response | [PurchaseOrdersController.cs#L188-L191](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188-L191) |
| `PurchaseOrderConstant.InvalidPoNumberMessage` | "Invalid purchase order number." | [PurchaseOrderConstant.cs#L85](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L85) |
| `PurchaseOrderConstant.InvalidPoNumberCode` | "INVALID_PO_NUMBER" | [PurchaseOrderConstant.cs#L86](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L86) |

---

## API Endpoint Details

### Endpoint 1: UC-008 Get a purchase order by number (rejection branch)

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders/{poNumber}` ([PurchaseOrdersController.cs#L171](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L171))  
**Name:** "Get a purchase order by number"  
**Auth:** `[Authorize]` unless `BYPASS_AUTH` ([L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28))  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |

#### Request Body Schema

```
GET /api/v1/purchase-orders/0
```

#### Request Body Model

Route parameter `int poNumber` ([L186](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L186)).

#### Response Body Schema (Error)

```json
{
  "success": false,
  "message": "Invalid purchase order number.",
  "data": null,
  "errors": [ "INVALID_PO_NUMBER" ],
  "statuscode": 400,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
Message, code and 400 from [PurchaseOrdersController.cs#L190](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L190); `success`, `data`, `timestamp` values depend on `ApiResponseHelper.CreateError`. [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:CreateError output]

#### Response Model (`CommonResponseDto<object>`)

Declared for 400 at [L182](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L182).

#### Processing Flow

1. `if (poNumber <= 0)` ([L188](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188)).
2. `return BadRequest(ApiResponseHelper.CreateError<object>(InvalidPoNumberMessage, [InvalidPoNumberCode], 400))` ([L190](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L190)).

---

## Request/Response Payload Schemas

### Route parameter (action parameter, no DTO)

| Property | .NET Type | Nullable | Name | Binding | Validation | Default | Mapped to |
|---|---|---|---|---|---|---|---|
| `poNumber` | `int` | no | route `poNumber` | route (inferred) | guard `poNumber > 0` ([L188](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188)) | `0` | `PurchaseOrderDetailsRequestDto.PurchaseOrderNumber` when valid |

### `PurchaseOrderDetailsRequestDto` (assembly `Costco.NationalApp.Dtos` v1.0.21, namespace `...DTOs.PurchaseOrder`, base `Pagination`) - built only when the number is valid

| Property | .NET Type | Nullable | Name | Binding | Validation | Default | Mapped to |
|---|---|---|---|---|---|---|---|
| `PurchaseOrderNumber` | `int` | no | route/JSON `poNumber` | `[FromRoute(Name = "poNumber")]` | none | `0` | `@poNumber INT` |
| `InOffset` | `int` | no | query `inOffset` | `[FromQuery]` | none | `0` | not passed to the database |
| `InLimit` | `int` | no | query `inLimit` | `[FromQuery]` | none | `10` | not passed to the database |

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

Not applicable - the guard returns before any service or repository call ([PurchaseOrdersController.cs#L188-L201](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188-L201)).

---

## Code Call Flows

### Flow 1: UC-008 Reject Invalid Purchase Order Number

```
GET /api/v1/purchase-orders/{poNumber<=0}
  -> pipeline (authentication, authorization)
     -> PurchaseOrdersController.GetPurchaseOrder (:186)
          -> if (poNumber <= 0) (:188)
          -> BadRequest(ApiResponseHelper.CreateError<object>(...)) (:190)
```

**Key Code Locations:** [PurchaseOrdersController.cs#L188-L191](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188-L191).

---

## Processing Workflows

### Workflow 1: UC-008 Reject Invalid Purchase Order Number

1. Request is authenticated.
2. Number is bound as `int`.
3. Guard fails and 400 is returned.

Database state after: unchanged.

---

## Eligibility Rules & Business Logic

### UC-008 BR-1: PO number must be greater than zero
[PurchaseOrdersController.cs#L188](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188).

### UC-008 BR-2: Rejection is silent
No `_logger` call occurs between [L188](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188) and [L191](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L191); logging starts at [L200](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L200).

---

## Error Handling & Exception Scenarios

### Error Response Format

`BadRequest(ApiResponseHelper.CreateError<object>(message, new List<string>{ code }, 400))`.

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-008 | `poNumber <= 0` | 400 `INVALID_PO_NUMBER` | [PurchaseOrdersController.cs#L188-L191](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188-L191) |
| UC-008 | Non-integer route value | 400 (model validation) | [PurchaseOrdersController.cs#L23](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L23) |

### Retry Logic & Circuit Breaker

Not applicable.

### Timeout Handling

Not applicable.

---

## Performance Considerations

### Database Query Optimization

Not applicable.

### API Response Times

Constant-time guard; no I/O.

### Scalability Notes

Stateless.

---

## Mermaid Sequence Diagrams

### UC-008 Reject Invalid Purchase Order Number - Success Path (rejection is the expected result)

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController.GetPurchaseOrder
    Client->>Ctl: GET /api/v1/purchase-orders/0
    Ctl->>Ctl: poNumber is 0 or less
    Ctl-->>Client: 400 INVALID_PO_NUMBER
```

### UC-008 Reject Invalid Purchase Order Number - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant MVC as Model binding
    Client->>MVC: GET /api/v1/purchase-orders/abc
    MVC-->>Client: 400 automatic validation
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-008 - `PurchaseOrdersController.cs:188-191`: rejected numbers are not logged.
2. **[TODO:VERIFY]** UC-008 - `Costco.Merch.Foundation.ExceptionHandling`: `CreateError` output and the framework 400 body.
