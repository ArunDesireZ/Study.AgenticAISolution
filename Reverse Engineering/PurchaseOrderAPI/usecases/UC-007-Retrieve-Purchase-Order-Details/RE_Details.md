# NationalBuying-Svc-PurchaseOrder - UC-007 Retrieve Purchase Order Details - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: DTO metadata (property names, types, attributes, defaults) read from `Costco.NationalApp.Dtos.dll` v1.0.21 (the version referenced in [Domain.csproj#L10](../../src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj#L10)) at `src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`, with a throwaway tool kept outside the workspace. Database column types from the [database document](../../docs/NationalApp_Dev_Master_DB-Database-Document.md). `PurchaseOrderService.cs` is not in the workspace; its behaviour is cited from the call graph ([callgraph.json#L2450](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L2450)).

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
Api            PurchaseOrdersController.GetPurchaseOrder              GET api/v{version}/purchase-orders/{poNumber}
Application    IPurchaseOrderService / PurchaseOrderService.GetPurchaseOrderAsync
Domain         IPurchaseOrderRepository, Result<T>, ErrorKeys
Infrastructure PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync -> FetchPurchaseOrderDataByPONumber (Dapper QueryMultiple)
Database       dbo.usp_GetPurchaseOrderFullDetails (SQL Server)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `PurchaseOrdersController.GetPurchaseOrder` | Validation (UC-008), logging, service call, `Result` to HTTP | [PurchaseOrdersController.cs#L186](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L186) |
| `IPurchaseOrderService.GetPurchaseOrderAsync` | Application contract | [IPurchaseOrderService.cs#L33](../../src/Costco.NationalApp.PurchaseOrder.Application/Interfaces/IPurchaseOrderService.cs#L33) |
| `PurchaseOrderService.GetPurchaseOrderAsync` | Logging, delegates to repository | `Application/Services/PurchaseOrderService.cs:37` (call graph) |
| `PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync` | Runs the procedure, assembles `PurchaseOrderDetailsDto` | [PurchaseOrderRepository.cs#L172](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L172) |
| `PurchaseOrderRepository.FetchPurchaseOrderDataByPONumber` | `QueryMultiple`: four reads | [PurchaseOrderRepository.cs#L91-L104](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L91-L104) |
| `InfraStructureConstant.USP_GetPurchaseOrderByPONumber` | = `usp_GetPurchaseOrderFullDetails` | [InfraStructureConstant.cs#L19](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Constant/InfraStructureConstant.cs#L19) |

---

## API Endpoint Details

### Endpoint 1: UC-007 Get a purchase order by number

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders/{poNumber}` ([PurchaseOrdersController.cs#L171](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L171))  
**Name:** "Get a purchase order by number" ([L172](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L172))  
**Auth:** `[Authorize]` unless `BYPASS_AUTH` ([L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28)); OAuth2 introspection (UC-010)  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L186)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |

#### Request Body Schema

```
GET /api/v1/purchase-orders/12345
```

#### Request Body Model

Route parameter `int poNumber` ([L186](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L186)); internal request `PurchaseOrderDetailsRequestDto { PurchaseOrderNumber = poNumber, InLimit = 1, InOffset = 0 }` ([L193-L198](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L193-L198)).

#### Response Body Schema (Success)

```json
{
  "success": true,
  "message": "Purchase order retrieval succeeded",
  "data": {
    "header": { "purchaseOrderId": 1, "poNumber": 12345, "description": "Test PO", "orderDate": "2026-01-01T00:00:00", "isSensitive": false, "isCanceled": false, "buyerId": 42, "locationId": 5, "vendorId": 77, "sizeScaleHeader": "", "createdByUser": "user", "createdUtc": "2026-01-01T00:00:00", "updatedByUser": "user", "updatedUtc": "2026-01-02T00:00:00" },
    "memo": { "memoId": 1, "purchaseOrderId": 1, "memoToVendor": null, "memoToCostco": null, "memoToProcessor": null },
    "payment": { "poPaymentId": 1, "purchaseOrderId": 1, "freightAllowance": 0, "terms": "N30" },
    "items": [ { "poItemDetailsId": 1, "purchaseOrderId": 1, "lineNumber": 1, "unitCost": 10.0, "qtyReceived": 5, "sizeScaleDetails": "0" } ]
  },
  "errors": [],
  "statuscode": 200,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
Abbreviated, illustrative values; member names are the `JsonPropertyName` values listed below. Message and 200 from [PurchaseOrdersController.cs#L211](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L211).

#### Response Model (`CommonResponseDto<PurchaseOrderDetailsDto>`; attribute declares `PurchaseOrderDto`)

[L181](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L181) declares `CommonResponseDto<PurchaseOrderDto>` but `result.Data` (a `PurchaseOrderDetailsDto`) is returned ([L207](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L207), [L211](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L211)). Declared statuses 200, 400, 401, 404, 204 ([L181-L185](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L181-L185)).

#### Processing Flow

1. Validate `poNumber > 0` ([L188-L191](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L188-L191)); failure is UC-008.
2. Build `PurchaseOrderDetailsRequestDto` ([L193-L198](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L193-L198)).
3. `LogInformationAsync("Starting single purchase order retrieval")` ([L200](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L200)).
4. `_purchaseOrderService.GetPurchaseOrderAsync(dto)` ([L201](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L201)).
5. `!IsSuccess || Data == null` leads to UC-009 ([L203-L207](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L203-L207)).
6. Log completion ([L210](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L210)), return `Ok(CreateSuccess(poDetails, message, 200))` ([L211](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L211)).

---

## Request/Response Payload Schemas

All DTOs: assembly `Costco.NationalApp.Dtos` v1.0.21, namespace `Costco.NationalApp.Dtos.DTOs.PurchaseOrder` unless stated. "Nullable" = nullable value type (`T?`) or `string?` annotation; "oblivious" = no nullable annotation. Defaults were read by instantiating the type; value-type defaults not listed are the CLR default.

### `PurchaseOrderDetailsRequestDto` (base `Pagination`, namespace `...Dtos.DTOs.Common`)

| Property | .NET Type | Nullable | Name | Binding | Validation | Default | Mapped to |
|---|---|---|---|---|---|---|---|
| `PurchaseOrderNumber` | `int` | no | route `poNumber`, JSON `poNumber` | `[FromRoute(Name = "poNumber")]` | none | `0` | `@poNumber INT` ([PurchaseOrderRepository.cs#L178](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L178)) |
| `InOffset` | `int` | no | query `inOffset` | `[FromQuery]` | none | `0` | not passed to the database |
| `InLimit` | `int` | no | query `inLimit` | `[FromQuery]` | none | `10` (controller sets `1`) | not passed to the database |

### `PurchaseOrderDetailsDto` (response `data`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Header` | `PurchaseOrderHeaderDto` | no | `header` | none | new instance (non-null) |
| `Memo` | `PurchaseOrderMemoDto?` | yes | `memo` | none | `null` |
| `Payment` | `PurchaseOrderPaymentDto?` | yes | `payment` | none | `null` |
| `Items` | `List<PurchaseOrderItemDto>` | no | `items` | none | empty list |

The repository always sets all four members ([PurchaseOrderRepository.cs#L192-L198](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L192-L198)).

### `PurchaseOrderHeaderDto` (result set 1; table `dbo.PurchaseOrderHeaders`)

| Property | .NET Type | Nullable | JSON name | Validation (message) | Default | Mapped column (DB type, nullability) |
|---|---|---|---|---|---|---|
| `PurchaseOrderId` | `int` | no | `purchaseOrderId` | `[Key]` | `0` | `PurchaseOrderId` (int, NOT NULL, PK) |
| `PONumber` | `int` | no | `poNumber` | `[Required]` ("Purchase order number is required.") | `0` | `PONumber` (int, NOT NULL) |
| `PONumberMaster` | `int?` | yes | `poNumberMaster` | none | `null` | `PONumberMaster` (int, NULL) |
| `KeyDate` | `DateTime?` | yes | `keyDate` | none | `null` | `KeyDate` (datetime2, NULL) |
| `ModifiedDate` | `DateTime?` | yes | `modifiedDate` | none | `null` | `ModifiedDate` (datetime2, NULL) |
| `Description` | `string?` | yes (annotated) | `description` | `[Required]` ("Purchase order description is required."), `[StringLength(255)]` ("Purchase order description cannot exceed 255 characters.") | `""` | `Description` (varchar(255), NOT NULL) |
| `OrderDate` | `DateTime` | no | `orderDate` | `[Required]` ("Order date is required.") | `0001-01-01` | `OrderDate` (datetime2, NOT NULL) |
| `ShipToArriveDate` | `DateTime?` | yes | `shipToArriveDate` | none | `null` | `ShipToArriveDate` (datetime2, NULL) |
| `POShippedDate` | `DateTime?` | yes | `poShippedDate` | none | `null` | `POShippedDate` (datetime2, NULL) |
| `POCompleteDate` | `DateTime?` | yes | `poCompleteDate` | none | `null` | `POCompleteDate` (datetime2, NULL) |
| `POPeriod` | `short?` | yes | `poPeriod` | none | `null` | `POPeriod` (smallint, NULL) |
| `POYear` | `short?` | yes | `poYear` | none | `null` | `POYear` (smallint, NULL) |
| `FreightOnBoard` | `string` | oblivious | `freightOnBoard` | `[StringLength(100)]` ("Freight On Board cannot exceed 100 characters.") | `null` | `FreightOnBoard` (varchar(100), NULL) |
| `Carrier` | `string` | oblivious | `carrier` | `[StringLength(100)]` ("Carrier cannot exceed 100 characters.") | `null` | `Carrier` (varchar(100), NULL) |
| `ShipPoint` | `string` | oblivious | `shipPoint` | `[StringLength(100)]` ("Ship point cannot exceed 100 characters.") | `null` | `ShipPoint` (varchar(100), NULL) |
| `BoxNumber` | `string` | oblivious | `boxNumber` | `[StringLength(20)]` ("Box number cannot exceed 20 characters.") | `null` | `BoxNumber` (varchar(20), NULL) |
| `IsSensitive` | `bool` | no | `isSensitive` | `[Required]` ("Sensitive flag is required.") | `false` | `IsSensitive` (bit, NOT NULL, default 0) |
| `IsCanceled` | `bool` | no | `isCanceled` | `[Required]` ("Canceled flag is required.") | `false` | `IsCanceled` (bit, NOT NULL, default 0) |
| `CanceledDate` | `DateTime?` | yes | `canceledDate` | none | `null` | `CanceledDate` (datetime2, NULL) |
| `IsReturnsAvailable` | `bool` | no | `isReturnsAvailable` | `[Required]` ("Returns available flag is required.") | `false` | `IsReturnsAvailable` (bit, NOT NULL, default 0) |
| `IsCallReportDone` | `bool` | no | `isCallReportDone` | `[Required]` ("Call report done flag is required.") | `false` | `IsCallReportDone` (bit, NOT NULL, default 0) |
| `IsRevised` | `bool` | no | `isRevised` | `[Required]` ("Revised flag is required.") | `false` | `IsRevised` (bit, NOT NULL, default 0) |
| `RevisedDate` | `DateTime?` | yes | `revisedDate` | none | `null` | `RevisedDate` (datetime2, NULL) |
| `IsSampleReceived` | `bool` | no | `isSampleReceived` | `[Required]` ("Sample received flag is required.") | `false` | `IsSampleReceived` (bit, NOT NULL, default 0) |
| `IsInvoiceReceived` | `bool` | no | `isInvoiceReceived` | `[Required]` ("Invoice received flag is required.") | `false` | `IsInvoiceReceived` (bit, NOT NULL, default 0) |
| `IsInspected` | `bool?` | yes | `isInspected` | none | `null` | `IsInspected` (bit, NULL) |
| `IsCompleted` | `bool?` | yes | `isCompleted` | none | `null` | `IsCompleted` (bit, NULL) |
| `GTAccDate` | `DateTime?` | yes | `gtAccDate` | none | `null` | `GTAccDate` (datetime2, NULL) |
| `LTAccDate` | `DateTime?` | yes | `ltAccDate` | none | `null` | `LTAccDate` (datetime2, NULL) |
| `PaidStatus` | `string` | oblivious | `paidStatus` | `[StringLength(1)]` ("Paid status must be a single character.") | `null` | `PaidStatus` (char(1), NULL, default 'A') |
| `BuyerId` | `int?` | yes | `buyerId` | none | `null` | `BuyerId` (int, NULL, FK Buyers) |
| `LocationId` | `long?` | yes | `locationId` | none | `null` | `LocationId` (bigint, NULL, FK Locations) |
| `SourceCompanyId` | `int?` | yes | `sourceCompanyId` | none | `null` | `SourceCompanyId` (int, NULL, FK SourceCompanies) |
| `DepartmentId` | `int?` | yes | `departmentId` | none | `null` | `DepartmentId` (int, NULL, no FK) |
| `VendorId` | `int?` | yes | `vendorId` | none | `null` | `VendorId` (int, NULL, FK Vendors) |
| `SoldToVendorId` | `int?` | yes | `soldToVendorId` | none | `null` | `SoldToVendorId` (int, NULL, FK Vendors) |
| `ProcVendorId` | `int?` | yes | `procVendorId` | none | `null` | `ProcVendorId` (int, NULL, FK Vendors) |
| `SAPVendorNumber` | `string` | oblivious | `sapVendorNumber` | `[StringLength(10)]` ("SAP vendor number cannot exceed 10 characters.") | `null` | `SAPVendorNumber` (char(10), NULL) |
| `SAPCostCenter` | `string` | oblivious | `sapCostCenter` | `[StringLength(10)]` ("SAP cost center cannot exceed 10 characters.") | `null` | `SapCostCenter` (char(10), NULL) |
| `SizeScaleHeader` | `string?` | yes (annotated) | `sizeScaleHeader` | `[Required]` ("Size scale header is required.") | `""` | `SizeScaleHeader` (nvarchar(MAX), NOT NULL, default N'') |
| `CreatedByUser` | `string?` | yes (annotated) | `createdByUser` | `[Required]` ("Created by user is required."), `[StringLength(255)]` ("Created by user cannot exceed 255 characters.") | `""` | `CreatedByUser` (varchar(255), NOT NULL) |
| `CreatedUtc` | `DateTime` | no | `createdUtc` | `[Required]` ("Created UTC date is required.") | `0001-01-01` | `CreatedUtc` (datetime2, NOT NULL) |
| `UpdatedByUser` | `string?` | yes (annotated) | `updatedByUser` | `[Required]` ("Updated by user is required."), `[StringLength(255)]` ("Updated by user cannot exceed 255 characters.") | `""` | `UpdatedByUser` (varchar(255), NOT NULL) |
| `UpdatedUtc` | `DateTime` | no | `updatedUtc` | `[Required]` ("Updated UTC date is required.") | `0001-01-01` | `UpdatedUtc` (datetime2, NOT NULL) |

### `PurchaseOrderMemoDto` (result set 2; table `dbo.PurchaseOrderMemos`)

| Property | .NET Type | Nullable | JSON name | Validation (message) | Default | Mapped column (DB type, nullability) |
|---|---|---|---|---|---|---|
| `MemoId` | `int` | no | `memoId` | `[Key]` | `0` | `MemoId` (int, NOT NULL, PK) |
| `PurchaseOrderId` | `int` | no | `purchaseOrderId` | `[Required]` ("Purchase order ID is required.") | `0` | `PurchaseOrderId` (int, NOT NULL, FK) |
| `MemoToVendor` | `string` | oblivious | `memoToVendor` | none | `null` | `MemoToVendor` (varchar(MAX), NULL) |
| `MemoToCostco` | `string` | oblivious | `memoToCostco` | none | `null` | `MemoToCostco` (varchar(MAX), NULL) |
| `MemoToProcessor` | `string` | oblivious | `memoToProcessor` | none | `null` | `MemoToProcessor` (varchar(MAX), NULL) |
| `CreatedByUser` | `string?` | yes (annotated) | `createdByUser` | `[Required]` ("Created by user is required."), `[StringLength(255)]` ("Created by user cannot exceed 255 characters.") | `""` | `CreatedByUser` (varchar(255), NOT NULL) |
| `CreatedUtc` | `DateTime` | no | `createdUtc` | `[Required]` ("Created UTC date is required.") | `0001-01-01` | `CreatedUtc` (datetime2, NOT NULL) |
| `UpdatedByUser` | `string?` | yes (annotated) | `updatedByUser` | `[Required]` ("Updated by user is required."), `[StringLength(255)]` ("Updated by user cannot exceed 255 characters.") | `""` | `UpdatedByUser` (varchar(255), NOT NULL) |
| `UpdatedUtc` | `DateTime` | no | `updatedUtc` | `[Required]` ("Updated UTC date is required.") | `0001-01-01` | `UpdatedUtc` (datetime2, NOT NULL) |

### `PurchaseOrderPaymentDto` (result set 3; table `dbo.PurchaseOrderPayments`)

| Property | .NET Type | Nullable | JSON name | Validation (message) | Default | Mapped column (DB type, nullability) |
|---|---|---|---|---|---|---|
| `POPaymentId` | `int` | no | `poPaymentId` | `[Key]` | `0` | `POPaymentId` (int, NOT NULL, PK) |
| `PurchaseOrderId` | `int` | no | `purchaseOrderId` | `[Required]` ("Purchase order ID is required.") | `0` | `PurchaseOrderId` (int, NOT NULL, FK) |
| `FreightAllowance` | `decimal` | no | `freightAllowance` | `[Required]` ("Freight allowance is required."), `[Range(0, 9999999999.99)]` ("Freight allowance is out of range.") | `0` | `FreightAllowance` (decimal, NOT NULL, default 0) |
| `ProcessingCost` | `decimal` | no | `processingCost` | `[Required]` ("Processing cost is required."), `[Range(0, 9999999999.99)]` ("Processing cost is out of range.") | `0` | `ProcessingCost` (decimal, NOT NULL, default 0) |
| `PaidMerch` | `decimal` | no | `paidMerch` | `[Required]` ("Paid merchandise amount is required."), `[Range(0, 9999999999.99)]` ("Paid merchandise amount is out of range.") | `0` | `PaidMerch` (decimal, NOT NULL, default 0) |
| `PaidFreight` | `decimal` | no | `paidFreight` | `[Required]` ("Paid freight amount is required."), `[Range(0, 9999999999.99)]` ("Paid freight amount is out of range.") | `0` | `PaidFreight` (decimal, NOT NULL, default 0) |
| `PaidProc` | `decimal` | no | `paidProc` | `[Required]` ("Paid processing amount is required."), `[Range(0, 9999999999.99)]` ("Paid processing amount is out of range.") | `0` | `PaidProc` (decimal, NOT NULL, default 0) |
| `Royalty` | `decimal` | no | `royalty` | `[Required]` ("Royalty amount is required."), `[Range(0, 9999999999.99)]` ("Royalty amount is out of range.") | `0` | `Royalty` (decimal, NOT NULL, default 0) |
| `UnitRebate1` | `decimal` | no | `unitRebate1` | `[Required]` ("Unit rebate amount is required."), `[Range(0, 9999999999.99)]` ("Unit rebate amount is out of range.") | `0` | `UnitRebate1` (decimal, NOT NULL, default 0) |
| `UnitRebate2` | `decimal` | no | `unitRebate2` | `[Required]` ("Unit rebate amount is required."), `[Range(0, 9999999999.99)]` ("Unit rebate amount is out of range.") | `0` | `UnitRebate2` (decimal, NOT NULL, default 0) |
| `AccountReceivableDiscount` | `decimal` | no | `accountReceivableDiscount` | `[Required]` ("Accounts receivable discount is required."), `[Range(0, 9999.99)]` ("Accounts receivable discount is out of range.") | `0` | `AccountReceivableDiscount` (decimal, NOT NULL, default 0) |
| `AccountPayableDiscount` | `decimal` | no | `accountPayableDiscount` | `[Required]` ("Accounts payable discount is required."), `[Range(0, 9999.99)]` ("Accounts payable discount is out of range.") | `0` | `AccountPayableDiscount` (decimal, NOT NULL, default 0) |
| `Terms` | `string` | oblivious | `terms` | `[StringLength(50)]` ("Terms cannot exceed 50 characters.") | `null` | `Terms` (varchar(50), NULL) |
| `FreightPayment` | `string` | oblivious | `freightPayment` | `[StringLength(50)]` ("Freight payment cannot exceed 50 characters.") | `null` | `FreightPayment` (varchar(50), NULL) |
| `AccountReceivableTerms` | `string` | oblivious | `accountReceivableTerms` | `[StringLength(50)]` ("Accounts receivable terms cannot exceed 50 characters.") | `null` | `AccountReceivableTerms` (varchar(50), NULL) |
| `CreatedByUser` | `string?` | yes (annotated) | `createdByUser` | `[Required]` ("Created by user is required."), `[StringLength(255)]` ("Created by user cannot exceed 255 characters.") | `""` | `CreatedByUser` (varchar(255), NOT NULL) |
| `CreatedUtc` | `DateTime` | no | `createdUtc` | `[Required]` ("Created UTC date is required.") | `0001-01-01` | `CreatedUtc` (datetime2, NOT NULL) |
| `UpdatedByUser` | `string?` | yes (annotated) | `updatedByUser` | `[Required]` ("Updated by user is required."), `[StringLength(255)]` ("Updated by user cannot exceed 255 characters.") | `""` | `UpdatedByUser` (varchar(255), NOT NULL) |
| `UpdatedUtc` | `DateTime` | no | `updatedUtc` | `[Required]` ("Updated UTC date is required.") | `0001-01-01` | `UpdatedUtc` (datetime2, NOT NULL) |

### `PurchaseOrderItemDto` (result set 4; table `dbo.PurchaseOrderItemDetails`)

| Property | .NET Type | Nullable | JSON name | Validation (message) | Default | Mapped column (DB type, nullability) |
|---|---|---|---|---|---|---|
| `POItemDetailsId` | `int` | no | `poItemDetailsId` | `[Key]` | `0` | `POItemDetailsId` (int, NOT NULL, PK) |
| `PurchaseOrderId` | `int` | no | `purchaseOrderId` | `[Required]` ("Purchase order ID is required.") | `0` | `PurchaseOrderId` (int, NOT NULL, FK) |
| `LineNumber` | `int` | no | `lineNumber` | `[Required]` ("Line number is required.") | `0` | `LineNumber` (int, NOT NULL, default 1) |
| `KeyDate` | `DateTime?` | yes | `keyDate` | none | `null` | `KeyDate` (datetime2, NULL) |
| `Style` | `string` | oblivious | `style` | `[StringLength(50)]` ("Style cannot exceed 50 characters.") | `null` | `Style` (varchar(50), NULL) |
| `ItemDescription` | `string` | oblivious | `itemDescription` | `[StringLength(255)]` ("Item description cannot exceed 255 characters.") | `null` | `ItemDescription` (varchar(255), NULL) |
| `Color` | `string` | oblivious | `color` | `[StringLength(50)]` ("Color cannot exceed 50 characters.") | `null` | `Color` (varchar(50), NULL) |
| `UnitSize` | `string` | oblivious | `unitSize` | `[StringLength(50)]` ("Unit size cannot exceed 50 characters.") | `null` | `UnitSize` (varchar(50), NULL) |
| `UnitCost` | `decimal` | no | `unitCost` | `[Required]` ("Unit cost is required."), `[Range(0, 9999999999.99)]` ("Unit cost is out of range.") | `0` | `UnitCost` (decimal, NOT NULL, default 0) |
| `UnitSell` | `decimal` | no | `unitSell` | `[Required]` ("Unit sell is required."), `[Range(0, 9999999999.99)]` ("Unit sell is out of range.") | `0` | `UnitSell` (decimal, NOT NULL, default 0) |
| `CostcoSell` | `decimal` | no | `costcoSell` | `[Required]` ("Costco sell is required."), `[Range(0, 9999999999.99)]` ("Costco sell is out of range.") | `0` | `CostcoSell` (decimal, NOT NULL, default 0) |
| `Retail` | `decimal` | no | `retail` | `[Required]` ("Retail is required."), `[Range(0, 9999999999.99)]` ("Retail is out of range.") | `0` | `Retail` (decimal, NOT NULL, default 0) |
| `MasterCarton` | `int` | no | `masterCarton` | `[Required]` ("Master carton is required.") | `0` | `MasterCarton` (int, NOT NULL, default 0) |
| `Weight` | `decimal?` | yes | `weight` | `[Range(0, 99999999.99)]` | `null` | `Weight` (decimal, NULL) |
| `Cube` | `decimal?` | yes | `cube` | `[Range(0, 9999999999.99)]` ("Unit sell is out of range.") | `null` | `Cube` (decimal, NULL) |
| `CostcoItemNumber` | `int?` | yes | `costcoItemNumber` | none | `null` | `CostcoItemNumber` (int, NULL) |
| `QtyReceived` | `int` | no | `qtyReceived` | `[Required]` ("Quantity received is required.") | `0` | `QtyReceived` (int, NOT NULL, default 0) |
| `SizeScaleDetails` | `string?` | yes (annotated) | `sizeScaleDetails` | `[Required]` ("Size scale details are required.") | `""` | `SizeScaleDetails` (nvarchar(MAX), NOT NULL, default N'0') |
| `CreatedByUser` | `string?` | yes (annotated) | `createdByUser` | `[Required]` ("Created by user is required."), `[StringLength(255)]` ("Created by user cannot exceed 255 characters.") | `""` | `CreatedByUser` (varchar(255), NOT NULL) |
| `CreatedUtc` | `DateTime` | no | `createdUtc` | `[Required]` ("Created UTC date is required.") | `0001-01-01` | `CreatedUtc` (datetime2, NOT NULL) |
| `UpdatedByUser` | `string?` | yes (annotated) | `updatedByUser` | `[Required]` ("Updated by user is required."), `[StringLength(255)]` ("Updated by user cannot exceed 255 characters.") | `""` | `UpdatedByUser` (varchar(255), NOT NULL) |
| `UpdatedUtc` | `DateTime` | no | `updatedUtc` | `[Required]` ("Updated UTC date is required.") | `0001-01-01` | `UpdatedUtc` (datetime2, NOT NULL) |

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`, namespace `...ExceptionHandling.Helpers`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

### `Result<T>` ([Result.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs#L7-L37))

`IsSuccess` (`bool`, private set), `Data` (`T?`), `ErrorMessage` (`string`, default `""`), `ErrorCode` (`string`, default `""`), `StatusCode` (`int`; `Success` sets 200).

### Stored procedure parameters (`usp_GetPurchaseOrderFullDetails`, [DB document#L3397](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L3397))

`@poNumber INT` (from `PurchaseOrderDetailsRequestDto.PurchaseOrderNumber`), `@outResult INT OUTPUT` ([PurchaseOrderRepository.cs#L178-L179](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L178-L179)).

---

## Database Schema & Tables

### dbo Schema - Key Objects

#### Stored procedure `dbo.usp_GetPurchaseOrderFullDetails` ([DB document#L3397](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L3397))

| Table | Operation | Purpose |
|---|---|---|
| `dbo.PurchaseOrderHeaders` | Read | Lookup of `PurchaseOrderId` by `PONumber`; result set 1 |
| `dbo.PurchaseOrderMemos` | Read | Result set 2 |
| `dbo.PurchaseOrderPayments` | Read | Result set 3 |
| `dbo.PurchaseOrderItemDetails` | Read | Result set 4, `ORDER BY LineNumber` |

Key logic: `@outResult = 0` initially; NULL PO number sets 50000; unknown PO number sets 50002 and the result sets are empty (no `THROW`); other errors set `ERROR_NUMBER()` and `THROW`.

#### dbo.PurchaseOrderHeaders / PurchaseOrderMemos / PurchaseOrderPayments / PurchaseOrderItemDetails

Column-level details (name, DB type, nullability, default, FK) are in the DTO tables above, column "Mapped column". Primary keys: `PurchaseOrderId` ([DB document#L218](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L218)), `MemoId` ([L303](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L303)), `POPaymentId` ([L321](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L321)), `POItemDetailsId` ([L272](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L272)). Columns not selected by the procedure: `ShipToAddress`, `RowVer` (header), `RowVer` on all four tables.

#### Supporting Configuration Tables

None read; reference ids are returned without joins.

---

## Code Call Flows

### Flow 1: UC-007 Retrieve Purchase Order Details

```
GET /api/v1/purchase-orders/{poNumber}
  -> PurchaseOrdersController.GetPurchaseOrder (PurchaseOrdersController.cs:186)
       -> poNumber > 0 (:188)
       -> ILogs.LogInformationAsync (:200)
       -> IPurchaseOrderService.GetPurchaseOrderAsync (:201)
            PurchaseOrderService.GetPurchaseOrderAsync (:37, call graph)
              -> ILogs.LogInformationAsync (:41)
              -> IPurchaseOrderRepository.GetPurchaseOrderByPONumberAsync
                   PurchaseOrderRepository.GetPurchaseOrderByPONumberAsync (:172)
                     -> GetDbConnection (:174), connection.Open (:175)
                     -> DynamicParameters.Add x2 (:178-:179)
                     -> FetchPurchaseOrderDataByPONumber (:181 -> :91) -> QueryMultiple(usp_GetPurchaseOrderFullDetails) (:94)
                          -> Read<PurchaseOrderHeaderDto>.FirstOrDefault (:99)
                          -> Read<PurchaseOrderMemoDto>.FirstOrDefault (:100)
                          -> Read<PurchaseOrderPaymentDto>.FirstOrDefault (:101)
                          -> Read<PurchaseOrderItemDto>.ToList (:102)
                     -> parameters.Get<int>("@outResult") (:183); log if non-zero (:184-:187)
                     -> hasData (:189) -> Success(new PurchaseOrderDetailsDto{...}) (:191-:198)
              -> ILogs.LogInformationAsync (:63)
       -> LogInformationAsync (:210) -> Ok(CreateSuccess(...)) (:211)
```

**Key Code Locations:** [GetPurchaseOrder#L186](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L186), [GetPurchaseOrderByPONumberAsync#L172](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L172), [FetchPurchaseOrderDataByPONumber#L91](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L91).

---

## Processing Workflows

### Workflow 1: UC-007 Retrieve Purchase Order Details

1. Request passes rate limiter, authentication and authorization (UC-010, UC-011).
2. Controller validates the number (UC-008) and builds the request DTO.
3. Controller and service log the start.
4. Repository runs the procedure and reads four result sets.
5. Repository assembles the DTO (empty objects for missing segments) and returns `Success`.
6. Controller logs completion and returns 200.

Database state after: unchanged (read-only).

---

## Eligibility Rules & Business Logic

### UC-007 BR-1: Success needs at least one non-empty segment
`hasData = header is not null || memo is not null || payment is not null || items.Count > 0` ([PurchaseOrderRepository.cs#L189](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L189)).

### UC-007 BR-2: Missing segments become empty objects
`Header = header ?? new()`, `Memo = memo ?? new()`, `Payment = payment ?? new()`, `Items = items ?? []` ([PurchaseOrderRepository.cs#L194-L197](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L194-L197)).

### UC-007 BR-3: Only the first memo and payment rows are used
`FirstOrDefault()` ([PurchaseOrderRepository.cs#L99-L101](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L99-L101)).

### UC-007 BR-4: Items ordered by `LineNumber`
`ORDER BY LineNumber` in the procedure ([DB document#L3397](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L3397)).

### UC-007 BR-5: Non-zero `@outResult` is logged
[PurchaseOrderRepository.cs#L183-L187](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L183-L187).

---

## Error Handling & Exception Scenarios

### Error Response Format

`ApiResponseHelper.CreateError<object>(message, new List<string>{ code }, statusCode)` ([PurchaseOrdersController.cs#L190](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L190), [L206](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L206)).

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-007 | `poNumber <= 0` | 400 | UC-008 |
| UC-007 | Not found | 204 | UC-009 |
| UC-007 | Non-integer route value | 400 (model validation) | [PurchaseOrdersController.cs#L23](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L23) |
| UC-007 | Missing/invalid token | 401 | UC-010 |
| UC-007 | Rate limit | 429 | UC-011 |
| UC-007 | SQL exception | via `ExceptionHandlingMiddleware` | [ProgramExtensions.cs#L71](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L71) |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Connection timeout 30 s ([appsettings.json#L3](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L3)); no command timeout passed ([PurchaseOrderRepository.cs#L94-L97](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L94-L97)).

---

## Performance Considerations

### Database Query Optimization

One header lookup by `PONumber`, then four keyed reads by `PurchaseOrderId`. Index coverage on `PONumber` is Not determined from source. The item list is not paged.

### API Response Times

Not determined from source.

### Scalability Notes

Synchronous Dapper and `connection.Open()` inside a method returning `Task.FromResult` ([PurchaseOrderRepository.cs#L172-L204](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L172-L204)); global limiter 100 requests per minute ([ProgramExtensions.cs#L120-L131](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L120-L131)).

---

## Mermaid Sequence Diagrams

### UC-007 Retrieve Purchase Order Details - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetPurchaseOrderFullDetails
    Client->>Ctl: GET /api/v1/purchase-orders/12345
    Ctl->>Svc: GetPurchaseOrderAsync(dto)
    Svc->>Repo: GetPurchaseOrderByPONumberAsync(dto)
    Repo->>DB: EXEC (@poNumber, @outResult OUTPUT)
    DB-->>Repo: header, memo, payment, items
    Repo-->>Svc: Result.Success(details)
    Svc-->>Ctl: Result.Success(details)
    Ctl-->>Client: 200 details
```

### UC-007 Retrieve Purchase Order Details - Error Path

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
    Ctl-->>Client: 204 (UC-009)
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-007 - `PurchaseOrderService.cs` (missing): logging and failure mapping.
2. **[TODO:VERIFY]** UC-007 - `PurchaseOrdersController.cs:196-197`: `InLimit`/`InOffset` set but not used by the procedure.
3. **[TODO:VERIFY]** UC-007 - `PurchaseOrdersController.cs:181`: declared response type differs from the returned type.
4. **[TODO:VERIFY]** UC-007 - `PurchaseOrderItemDto.Cube`: range message says "Unit sell is out of range."
5. **[TODO:VERIFY]** UC-007 - `PurchaseOrderRepository.cs:194-196`: empty `new()` segments serialize zero/`0001-01-01` values that look like real data.
6. **[TODO:VERIFY]** UC-007 - `Costco.Merch.Foundation.ExceptionHandling`: `CommonResponseDto` defaults and `ApiResponseHelper` output.
