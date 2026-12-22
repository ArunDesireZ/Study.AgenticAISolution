# NationalBuying-Svc-PurchaseOrder - UC-004 Feature: Page Through Search Results

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

A caller controls how many purchase orders a search returns and where the page starts using `inOffset` and `inLimit`. The service applies defaults, caps the page size, and rejects invalid values.

---

## UC-004 Feature: Page Through Search Results

### Feature Description

1. The caller adds `inOffset` (rows to skip) and `inLimit` (rows to return) to the search query.
2. The values are bound into the DTO and passed to the stored procedure, which validates and applies them.
3. The page is returned ordered by PO number.

### Acceptance Criteria

#### UC-004-AC1: Defaults when paging parameters are omitted
**Given** the caller supplies neither `inOffset` nor `inLimit`
**When** the request is bound
**Then** the DTO supplies `InOffset = 0` and `InLimit = 10`, and the repository always passes these DTO values (the procedure's own defaults 0 and 50 never apply), so at most 10 purchase orders are returned.

#### UC-004-AC2: Page selection
**Given** `inOffset = n` and `inLimit = m` with valid values
**When** the search runs
**Then** the system skips the first `n` ordered rows and returns at most `m` rows.

#### UC-004-AC3: Page size cap
**Given** `inLimit` is greater than 5000
**When** the search runs
**Then** the procedure reduces the limit to 5000.

#### UC-004-AC4: Negative offset rejected
**Given** `inOffset` is less than 0
**When** the search runs
**Then** the procedure raises error 50000 ("@inOffset must be >= 0.") and no list is returned; the repository does not catch it, so the error propagates to the global exception handling. [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:HTTP status and body produced by ExceptionHandlingMiddleware for a SqlException]

#### UC-004-AC5: Non-positive limit rejected
**Given** `inLimit` is 0 or negative (including an explicit `inLimit=0`)
**When** the search runs
**Then** the procedure raises error 50001 ("@inLimit must be positive.") with the same propagation as AC4.

#### UC-004-AC6: Non-numeric paging values
**Given** `inOffset` or `inLimit` cannot be parsed as an integer
**When** the request is bound
**Then** automatic model validation answers HTTP 400 before the action runs.

#### UC-004-AC7: Offset beyond the last row
**Given** `inOffset` is greater than or equal to the number of matching rows
**When** the page is built
**Then** no rows are returned and the no-match outcome of UC-005 applies.

#### UC-004-AC8: Total count not exposed
**Given** the procedure returns a `TotalCount` column
**When** rows are mapped to `PurchaseOrderDto`
**Then** `TotalCount` is dropped because the DTO has no such property, so callers cannot learn the total number of matching orders.

---

## Technical Notes & Considerations

### Architecture & Integration Points

Paging runs in the database: `ORDER BY PurchaseOrderNumber OFFSET @inOffset ROWS FETCH NEXT @inLimit ROWS ONLY`. Parameters are added in [PurchaseOrderRepository.cs#L137-L138](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L137-L138).

### Exception Scenarios

| Scenario | Result |
|---|---|
| offset < 0 | SQL error 50000 |
| limit <= 0 | SQL error 50001 |
| non-integer value | 400 (model validation) |

### Data Model Relationships

Same as UC-003.

### Configuration & Settings

None specific.

---

## Open Items

1. [TODO:VERIFY:Costco.Merch.Foundation.ExceptionHandling:mapping of SqlException 50000/50001 to an HTTP response]
2. [TODO:VERIFY:Costco.NationalApp.Dtos:Pagination defaults (limit 10) differ from the stored-procedure default (50); confirm intent]
3. [TODO:VERIFY:Costco.NationalApp.Dtos:PurchaseOrderDto lacks TotalCount; confirm whether callers need it]

---

## Glossary

| Term | Definition |
|------|-----------|
| **inOffset** | Number of ordered rows to skip |
| **inLimit** | Maximum number of rows to return |
