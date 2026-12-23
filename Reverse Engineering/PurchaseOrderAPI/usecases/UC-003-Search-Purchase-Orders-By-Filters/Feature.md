# NationalBuying-Svc-PurchaseOrder - UC-003 Feature: Search Purchase Orders By Filters

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

An authenticated caller searches purchase orders by any combination of optional filters and receives the matching purchase order summaries ordered by PO number. This use case covers the successful search; paging is UC-004, the no-match outcome UC-005 and the content of each summary UC-006.

---

## UC-003 Feature: Search Purchase Orders By Filters

### Feature Description

1. The caller sends `GET /api/v1/purchase-orders` with optional query parameters `poNumber`, `masterPONumber`, `itemNumber`, `buyerId`, `vendorId`, `locationId`, `sourceCompanyId`, `poDescription`, `brandDescription`, `inOffset`, `inLimit`.
2. The service logs the start, queries purchase orders joined with item lines, buyer, vendor, location and source company, and logs completion.
3. The matching summaries are returned in a `CommonResponseDto<List<PurchaseOrderDto>>`.

### Acceptance Criteria

#### UC-003-AC1: Query-string binding
**Given** the caller supplies filters on the query string
**When** the request is bound
**Then** each filter is read from its query name (`poNumber` -> `PurchaseOrderNumber`, `masterPONumber` -> `MasterPurchaseOrderNumber`, `itemNumber`, `buyerId`, `vendorId`, `locationId` (long), `sourceCompanyId`, `poDescription`, `brandDescription`), because the DTO properties carry `[FromQuery]`.

#### UC-003-AC2: All filters optional and combined with AND
**Given** none, some or all filters are supplied
**When** the search runs
**Then** filters that are not supplied are ignored and all supplied filters must match.

#### UC-003-AC3: Exact-match numeric filters
**Given** a PO number, master PO number, item number, buyer id, vendor id, location id or source company id
**When** the search runs
**Then** only purchase orders whose corresponding value equals it are returned; the item number matches if any item line of the order has it.

#### UC-003-AC4: Text filters
**Given** `poDescription` and/or `brandDescription`
**When** the search runs
**Then** the stored procedure trims the text, treats blank as not supplied, and matches POs whose description (PO description) or any item description (brand description) contains the text anywhere.

#### UC-003-AC5: Result ordering
**Given** several purchase orders match
**When** the page is built
**Then** the results are ordered by PO number ascending.

#### UC-003-AC6: Success response
**Given** at least one purchase order matches
**When** the search completes
**Then** the system responds HTTP 200 with message "Completed Purchase Order Search Operation", `success=true`, `statuscode=200` and the list.

#### UC-003-AC7: Operation logging
**Given** a search is executed
**When** it starts and when it completes successfully
**Then** the controller logs "Starting Purchase Order Search Operation" (with the filter values; `locationId` is logged as `depotId`) and "Completed Purchase Order Search Operation" (with result count, search date and filters); the service logs at start and completion.

#### UC-003-AC8: Parameters passed to the database
**Given** a search request
**When** the repository runs the stored procedure
**Then** it passes `@poNumber, @masterPONumber, @itemNumber, @buyerId, @vendorId, @locationId, @sourceCompanyId, @poDescription, @brandDescription, @inOffset, @inLimit` and an `@outResult` output; a non-zero `@outResult` is logged as "Stored procedure returned outResult: {n}".

#### UC-003-AC9: Read-only
**Given** any search
**When** it runs
**Then** no table is changed.

---

## Technical Notes & Considerations

### Architecture & Integration Points

`PurchaseOrdersController.SearchPurchaseOrders` -> `IPurchaseOrderService.SearchPurchaseOrdersAsync` -> `IPurchaseOrderRepository.GetAllPurchaseOrdersAsync` -> Dapper `usp_GetFilteredPurchaseOrders`. Authentication: UC-010. The service implementation file is not present in the workspace although it is registered ([DependencyInjection.cs#L23](../../src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs#L23)). [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:file missing from workspace]

### Exception Scenarios

See UC-004 (paging errors), UC-005 (no match), UC-010 (401), UC-011 (429).

### Data Model Relationships

```
PurchaseOrderHeaders (1) --- (0..n) PurchaseOrderItemDetails
PurchaseOrderHeaders (n) --- (0..1) Buyers / Vendors / Locations / SourceCompanies
```

### Configuration & Settings

`ConnectionStrings:DefaultConnection` ([appsettings.json#L3](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L3)); `Serilog`.

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs:service file missing from the workspace; behaviour taken from the call graph and unit-test names]
2. [TODO:VERIFY:Costco.NationalApp.PurchaseOrder.Infrastructure:`locationId` is a `long` in the DTO but `@locationId INT` in the stored procedure]
3. [TODO:VERIFY:docs/NationalApp_Dev_Master_DB-Database-Document.md:connection string targets NPODATA in appsettings.json and NationalApp_Dev_Master_DB in appsettings.Development.json]

---

## Glossary

| Term | Definition |
|------|-----------|
| **PO** | Purchase order |
| **Master PO** | Parent PO number a PO is grouped under |
| **Depot / Location** | Receiving location of a PO |
| **Source company** | Company the goods are sourced from |
