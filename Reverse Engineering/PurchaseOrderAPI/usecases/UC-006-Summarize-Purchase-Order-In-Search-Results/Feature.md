# NationalBuying-Svc-PurchaseOrder - UC-006 Feature: Summarize Purchase Order In Search Results

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

Each purchase order in a search result is a one-row summary built from the order header, its item lines and reference data: totals, counts, the single item's identity when there is exactly one line, and descriptive names for buyer, vendor, depot and source company.

---

## UC-006 Feature: Summarize Purchase Order In Search Results

### Feature Description

For each matching header the stored procedure groups its item lines and returns one `PurchaseOrderDto` row.

### Acceptance Criteria

#### UC-006-AC1: Header attributes
**Given** a purchase order matches
**When** its summary is built
**Then** it contains `purchaseOrderId`, `purchaseOrderNumber`, `poNumberMaster`, `poDescription`, `poPeriod`, `poYear`, `boxNumber`, `paidStatus`, and audit values `createdUser`, `createdDate`, `modifiedUser`, `modifiedDate` taken from the header's `CreatedByUser`, `CreatedUtc`, `UpdatedByUser`, `UpdatedUtc`.

#### UC-006-AC2: Reference names
**Given** the header references a buyer, vendor, source company and location
**When** its summary is built
**Then** `buyer`, `vendor`, `sourceCompany` are the names and `depot` is the location number; a missing reference gives `null` (LEFT JOIN).

#### UC-006-AC3: Total cost
**Given** a purchase order has item lines
**When** its summary is built
**Then** `totalCost` = sum over the lines of `QtyReceived x UnitCost`.

#### UC-006-AC4: Quantity and item count
**Given** a purchase order has item lines
**When** its summary is built
**Then** `quantity` = sum of `QtyReceived` and `itemCount` = number of lines.

#### UC-006-AC5: Single-line order
**Given** a purchase order has exactly one line
**When** its summary is built
**Then** `itemNumber` is the line's item number, `brandDescription` its item description and `itemHyperLink` is `false`.

#### UC-006-AC6: Multi-line order
**Given** a purchase order has more than one line
**When** its summary is built
**Then** `itemNumber` and `brandDescription` are `null` and `itemHyperLink` is `true`, signalling the caller to open the order details (UC-007).

#### UC-006-AC7: Order without lines
**Given** a purchase order has no item lines
**When** its summary is built
**Then** `itemCount` is 0, `totalCost` and `quantity` are `null` (SUM over no rows), `itemNumber` and `brandDescription` are the single-line values over no rows (`null`) and `itemHyperLink` is `false`. [TODO:VERIFY:docs/NationalApp_Dev_Master_DB-Database-Document.md:behaviour for headers without item lines]

#### UC-006-AC8: Filtered lines affect the totals
**Given** an `itemNumber` or `brandDescription` filter is supplied
**When** the summary is computed
**Then** the filter is applied before grouping, so totals and counts cover only the matching lines. [TODO:VERIFY:docs/NationalApp_Dev_Master_DB-Database-Document.md:confirm intended behaviour]

#### UC-006-AC9: Field validation attributes are not enforced on output
**Given** the DTO carries validation attributes (e.g. `PODescription` required, max 255)
**When** the response is serialized
**Then** the attributes are not evaluated; they document the intended constraints for forward engineering.

---

## Technical Notes & Considerations

### Architecture & Integration Points

All aggregation is in `usp_GetFilteredPurchaseOrders`; the repository only maps columns to `PurchaseOrderDto` by name through Dapper.

### Exception Scenarios

None specific; see UC-003 to UC-005.

### Data Model Relationships

```
PurchaseOrderHeaders (1) --- (0..n) PurchaseOrderItemDetails   -> totals, count
PurchaseOrderHeaders (n) --- (0..1) Buyers, Vendors, SourceCompanies, Locations -> names / depot
```

### Configuration & Settings

None.

---

## Open Items

1. [TODO:VERIFY:Costco.NationalApp.Dtos:PurchaseOrderDto.Depot is short? while Locations.LocationNumber is int]
2. [TODO:VERIFY:docs/NationalApp_Dev_Master_DB-Database-Document.md:totals for filtered lines and for headers without lines]
3. [TODO:VERIFY:Costco.NationalApp.Dtos:PurchaseOrderDto.TotalCost range 0..9999999999.99 versus decimal sums]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Item hyperlink** | Flag telling the UI the order has several lines and its details should be opened |
| **QtyReceived** | Quantity received for an item line |
| **UnitCost** | Cost per unit of an item line |
