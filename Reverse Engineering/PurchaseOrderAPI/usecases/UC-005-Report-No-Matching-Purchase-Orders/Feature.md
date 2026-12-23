# NationalBuying-Svc-PurchaseOrder - UC-005 Feature: Report No Matching Purchase Orders

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

When a search finds no purchase orders, the repository reports a failure "Purchase order not found" with status 204, and the controller logs the failure and returns that status and message.

---

## UC-005 Feature: Report No Matching Purchase Orders

### Feature Description

1. A valid search matches no row (or the requested page is empty).
2. The repository returns `Failure("Purchase order not found", "Purchase order not found", 204)`.
3. The service passes the failure on (a unit test also expects a failure when the repository returns an empty successful list).
4. The controller logs an error and returns status 204.

### Acceptance Criteria

#### UC-005-AC1: Empty result becomes a failure
**Given** the stored procedure returns zero rows
**When** the repository evaluates the result
**Then** it returns a failed `Result` with message "Purchase order not found", error code "Purchase order not found" and status code 204.

#### UC-005-AC2: Service treats an empty list as failure
**Given** the repository returns a successful but empty list
**When** the service processes it
**Then** the service returns a failure (evidence: unit test `SearchPurchaseOrdersAsync_ReturnsFailure_WhenRepositoryReturnsEmptyList`). [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:message and status code used (service file missing)]

#### UC-005-AC3: Controller logs and returns the failure status
**Given** the service result is not successful
**When** the controller handles it
**Then** it logs "An error occurred while searching for Purchase Orders" with the message, code, status code and search parameters, and returns `StatusCode(result.StatusCode, error body)` with `errors = [error code]`.

#### UC-005-AC4: HTTP 204 carries no body
**Given** the status code is 204 No Content
**When** the response is written
**Then** HTTP semantics and ASP.NET Core send no response body, so callers see an empty 204 rather than the error envelope. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:observe the actual response body for a 204]

#### UC-005-AC5: Documented contradictions
**Given** the controller XML docs say a successful search with no rows returns 200 and the Swagger default describes 204 as "Not Found"
**When** the behaviour is compared
**Then** the implemented behaviour is the 204 failure; the documentation is inconsistent.

#### UC-005-AC6: Output code logging
**Given** the procedure sets a non-zero `@outResult`
**When** the repository finishes
**Then** it logs "Stored procedure returned outResult: {n}" regardless of whether rows were found.

---

## Technical Notes & Considerations

### Architecture & Integration Points

Failure is produced in [PurchaseOrderRepository.cs#L149-L151](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L149-L151) and mapped in [PurchaseOrdersController.cs#L127-L146](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L127-L146).

### Exception Scenarios

| Scenario | Result |
|---|---|
| No rows | 204 |
| Constants `NoContentPurchaseOrderSearch` / `PurchaseOrderNotFoundCode` | declared but not referenced in visible source |

### Data Model Relationships

Same as UC-003.

### Configuration & Settings

None.

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:service file missing; failure message/status]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs:NoContentPurchaseOrderSearch and PurchaseOrderNotFoundCode are unused in visible source]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:contradictory docs (200 with empty list vs 204)]

---

## Glossary

| Term | Definition |
|------|-----------|
| **204 No Content** | HTTP status with no response body |
| **Result failure** | Internal `Result<T>` with `IsSuccess = false`, message, error code and status |
