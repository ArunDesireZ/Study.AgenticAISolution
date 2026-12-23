# NationalBuying-Svc-PurchaseOrder - UC-007 Feature: Retrieve Purchase Order Details

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

An authenticated caller supplies a purchase order number and receives the full purchase order: header, memo, payment terms and all item lines. Rejection of an invalid number is UC-008; an unknown number is UC-009.

---

## UC-007 Feature: Retrieve Purchase Order Details

### Feature Description

1. The caller sends `GET /api/v1/purchase-orders/{poNumber}` with a number greater than 0.
2. The controller logs the start and calls the service with `PurchaseOrderNumber = poNumber`, `InLimit = 1`, `InOffset = 0`.
3. The repository runs `usp_GetPurchaseOrderFullDetails`, reads four result sets (header, memo, payment, items) and returns them in one `PurchaseOrderDetailsDto`.
4. The controller logs completion and returns HTTP 200 with the message "Purchase order retrieval succeeded".

### Acceptance Criteria

#### UC-007-AC1: Full details returned
**Given** the PO number exists and the caller is authenticated
**When** the caller requests it
**Then** the system responds HTTP 200, `success=true`, message "Purchase order retrieval succeeded", and `data = { header, memo, payment, items }`.

#### UC-007-AC2: Header content
**Given** the purchase order exists
**When** the header is read
**Then** it contains the columns of `PurchaseOrderHeaderDto` (ids, dates, shipping, status flags, accounting dates, buyer/vendor/location/source company/department ids, SAP numbers, size-scale header and audit fields) exactly as stored; reference values are returned as ids, not names.

#### UC-007-AC3: Memo and payment content
**Given** the purchase order has memo and payment rows
**When** they are read
**Then** `memo` holds `MemoToVendor`, `MemoToCostco`, `MemoToProcessor` plus audit fields and `payment` holds the freight, processing, paid, royalty, rebate, discount amounts and terms plus audit fields (first row of each result set only).

#### UC-007-AC4: Item lines
**Given** the purchase order has item lines
**When** they are read
**Then** `items` lists all lines ordered by `LineNumber` with style, description, colour, size, costs, prices, carton, weight, cube, item number, quantity received and size-scale details.

#### UC-007-AC5: Missing segments are returned as empty objects
**Given** the purchase order exists but has no memo, no payment or no items
**When** the details are assembled
**Then** a missing header, memo or payment is replaced by a new empty DTO (default values, e.g. zero ids and `0001-01-01` dates) and missing items by an empty list, so the response always contains all four members.

#### UC-007-AC6: Stored-procedure output code logged
**Given** the procedure sets `@outResult` to a non-zero value
**When** the repository finishes
**Then** it logs "Stored procedure returned outResult: {n}".

#### UC-007-AC7: Operation logging
**Given** a successful retrieval
**When** it starts and finishes
**Then** the controller logs "Starting single purchase order retrieval" and "Completed single purchase order retrieval" with `{ poNumber }`; the service logs at start and completion.

#### UC-007-AC8: Route binding
**Given** `poNumber` in the route is not an integer
**When** the request is bound
**Then** automatic model validation answers HTTP 400 before the action runs.

#### UC-007-AC9: Read-only
**Given** any retrieval
**When** it runs
**Then** no table is changed.

---

## Technical Notes & Considerations

### Architecture & Integration Points

`PurchaseOrdersController.GetPurchaseOrder` -> `IPurchaseOrderService.GetPurchaseOrderAsync` -> `IPurchaseOrderRepository.GetPurchaseOrderByPONumberAsync` -> Dapper `usp_GetPurchaseOrderFullDetails` (`InfraStructureConstant.USP_GetPurchaseOrderByPONumber`). The service source file is not in the workspace. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:service file missing]

### Exception Scenarios

See UC-008, UC-009, UC-010, UC-011.

### Data Model Relationships

```
PurchaseOrderHeaders (1) --- (0..1) PurchaseOrderMemos
PurchaseOrderHeaders (1) --- (0..1) PurchaseOrderPayments
PurchaseOrderHeaders (1) --- (0..n) PurchaseOrderItemDetails
```

### Configuration & Settings

`ConnectionStrings:DefaultConnection` ([appsettings.json#L3](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L3)).

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:service file missing; confirm logging and failure mapping]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:InLimit=1/InOffset=0 are set but the procedure has no paging parameters]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs:ProducesResponseType declares PurchaseOrderDto while PurchaseOrderDetailsDto is returned]
4. [TODO:VERIFY:Costco.NationalApp.Dtos:PurchaseOrderItemDto.Cube range message says "Unit sell is out of range."]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Header** | Core purchase order record |
| **Memo** | Notes to vendor, Costco and processor |
| **Payment** | Freight, processing, paid amounts, rebates, discounts and terms |
| **Item line** | One product row on the purchase order |
| **Size scale** | JSON-like text describing quantities per size |
