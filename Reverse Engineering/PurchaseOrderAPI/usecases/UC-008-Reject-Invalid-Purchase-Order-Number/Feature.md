# NationalBuying-Svc-PurchaseOrder - UC-008 Feature: Reject Invalid Purchase Order Number

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

A request for purchase order details with a number of 0 or less is rejected immediately with HTTP 400, error code `INVALID_PO_NUMBER`; no service call, database access or logging happens.

---

## UC-008 Feature: Reject Invalid Purchase Order Number

### Feature Description

1. The caller requests `GET /api/v1/purchase-orders/{poNumber}`.
2. `poNumber` binds as an integer that is 0 or negative.
3. The controller returns 400 with message "Invalid purchase order number." and code `INVALID_PO_NUMBER`.

### Acceptance Criteria

#### UC-008-AC1: Zero or negative number rejected
**Given** `poNumber <= 0`
**When** the caller requests the purchase order
**Then** the system responds HTTP 400 with `success=false`, message "Invalid purchase order number.", `errors=["INVALID_PO_NUMBER"]`, `statuscode=400`.

#### UC-008-AC2: Rejection happens before any work
**Given** `poNumber <= 0`
**When** the controller evaluates it
**Then** the service and repository are not called, no database access occurs, and no log entry is written.

#### UC-008-AC3: Valid numbers continue
**Given** `poNumber >= 1`
**When** the controller evaluates it
**Then** the request continues as UC-007 / UC-009.

#### UC-008-AC4: Non-integer route value
**Given** `poNumber` is not an integer (for example `abc` or a value above `int.MaxValue`)
**When** the request is bound
**Then** automatic model validation answers HTTP 400 before the action runs (different body from AC1).

#### UC-008-AC5: Authentication still applies
**Given** the caller has no valid bearer token
**When** the request is made
**Then** HTTP 401 is returned before the number is checked (UC-010).

---

## Technical Notes & Considerations

### Architecture & Integration Points

Validation is a guard at the top of `PurchaseOrdersController.GetPurchaseOrder` ([PurchaseOrdersController.cs#L188-L191](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188-L191)). Constants: [PurchaseOrderConstant.cs#L85-L86](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L85-L86).

### Exception Scenarios

| Scenario | Result |
|---|---|
| `poNumber <= 0` | 400 `INVALID_PO_NUMBER` |
| non-integer | 400 (framework) |

### Data Model Relationships

```
Not applicable - no database access.
```

### Configuration & Settings

None.

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:no log entry is written for rejected numbers]
2. [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:body shape of the framework 400 for non-integer values]

---

## Glossary

| Term | Definition |
|------|-----------|
| **INVALID_PO_NUMBER** | Error code returned for a number of 0 or less |
