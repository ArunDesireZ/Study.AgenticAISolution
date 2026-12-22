# NationalBuying-Svc-PurchaseOrder - UC-009 Feature: Report Purchase Order Not Found

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

When no purchase order exists for a valid number, the repository reports a failure "Purchase order not found" with status 204; the controller logs "Purchase order not found" and returns that status.

---

## UC-009 Feature: Report Purchase Order Not Found

### Feature Description

1. The caller requests `GET /api/v1/purchase-orders/{poNumber}` with `poNumber > 0` that does not exist.
2. The procedure returns empty result sets and sets `@outResult = 50002`.
3. The repository finds no data and returns `Failure("Purchase order not found", "Purchase order not found", 204)`.
4. The controller logs and returns the failure status.

### Acceptance Criteria

#### UC-009-AC1: Unknown number becomes a failure
**Given** no purchase order has the requested number
**When** the repository evaluates header, memo, payment and items
**Then** all are empty (`hasData = false`) and the repository returns a failed `Result` with message "Purchase order not found", error code "Purchase order not found" and status 204.

#### UC-009-AC2: Controller handling
**Given** the service result is not successful, or successful with `Data == null`
**When** the controller evaluates it
**Then** it logs "Purchase order not found" with `{ poNumber }` and returns `StatusCode(result.StatusCode, error body)` with `errors = [result.ErrorCode]`.

#### UC-009-AC3: Output code logged
**Given** the procedure sets `@outResult = 50002`
**When** the repository finishes
**Then** it logs "Stored procedure returned outResult: 50002".

#### UC-009-AC4: HTTP 204 carries no body
**Given** the failure status is 204 No Content
**When** the response is written
**Then** HTTP semantics send no body, so callers see an empty 204; the controller attribute also declares 404 but the implementation does not produce it. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:observe the actual status and body for an unknown number]

#### UC-009-AC5: Same log message for every failure
**Given** any failed result (not only not-found)
**When** the controller logs it
**Then** the message is "Purchase order not found".

#### UC-009-AC6: Read-only
**Given** a not-found lookup
**When** it runs
**Then** no table is changed.

---

## Technical Notes & Considerations

### Architecture & Integration Points

Failure is created in [PurchaseOrderRepository.cs#L199](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L199) and mapped in [PurchaseOrdersController.cs#L203-L207](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203-L207). The service is a pass-through per its call graph (calls `Failure`/`Success`). [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:service file missing]

### Exception Scenarios

| Scenario | Result |
|---|---|
| Unknown number | 204 |
| Constant `PurchaseOrderNotFoundCode` ("PURCHASE_ORDER_NOT_FOUND") | declared but not referenced in visible source |

### Data Model Relationships

```
PurchaseOrderHeaders -- no row with PONumber = requested number
```

### Configuration & Settings

None.

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs:PurchaseOrderNotFoundCode unused; Swagger and attributes declare 404 while 204 is returned]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:service file missing]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:body actually sent with status 204]

---

## Glossary

| Term | Definition |
|------|-----------|
| **outResult 50002** | Procedure output code meaning "no purchase order found" |
| **204 No Content** | HTTP status with no response body |
