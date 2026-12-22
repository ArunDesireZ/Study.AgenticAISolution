# NationalBuying-Svc-PurchaseOrder - UC-003 Search Purchase Orders By Filters - Technical Reverse Engineering Details

> Generated on: **2026-10-09 00:00 UTC**

> Evidence note: `PurchaseOrderService.cs` is registered ([DependencyInjection.cs#L23](../../src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs#L23)) but is not present in the workspace; its behaviour is cited from the call graph ([callgraph.json#L2426](../../docs/call-graphs/NationalBuying-Svc-PurchaseOrder.callgraph.json#L2426)) and unit-test names. DTO metadata comes from `Costco.NationalApp.Dtos.dll` v1.0.21 (the version referenced in [Domain.csproj#L10](../../src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj#L10)), read from `src/Costco.NationalApp.PurchaseOrder/bin/Debug/net8.0/`.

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
Api            PurchaseOrdersController.SearchPurchaseOrders      GET api/v{version}/purchase-orders
Application    IPurchaseOrderService / PurchaseOrderService.SearchPurchaseOrdersAsync -> GetAll
Domain         IPurchaseOrderRepository, Result<T>, ErrorKeys
Infrastructure PurchaseOrderRepository.GetAllPurchaseOrdersAsync -> FetchPurchaseOrderData (Dapper QueryMultiple)
Database       dbo.usp_GetFilteredPurchaseOrders (SQL Server)
```

### Key Components

| Component | Responsibility | Location |
|-----------|-----------------|----------|
| `PurchaseOrdersController.SearchPurchaseOrders` | Logging, service call, `Result` to HTTP mapping | [PurchaseOrdersController.cs#L104](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L104) |
| `IPurchaseOrderService.SearchPurchaseOrdersAsync` | Application contract | [IPurchaseOrderService.cs#L21](../../src/Costco.NationalApp.PurchaseOrder.Application/Interfaces/IPurchaseOrderService.cs#L21) |
| `PurchaseOrderService.SearchPurchaseOrdersAsync` / `GetAll` | Logging, delegate to repository, success/failure | `Application/Services/PurchaseOrderService.cs:72`, `:116` (call graph) |
| `PurchaseOrderRepository.GetAllPurchaseOrdersAsync` | Builds 12 parameters, runs procedure, maps to `Result` | [PurchaseOrderRepository.cs#L122](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L122) |
| `PurchaseOrderRepository.FetchPurchaseOrderData` | `QueryMultiple` + `Read<PurchaseOrderDto>` | [PurchaseOrderRepository.cs#L64](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L64) |
| `InfraStructureConstant` | Procedure and parameter names | [InfraStructureConstant.cs#L18-L42](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Constant/InfraStructureConstant.cs#L18-L42) |
| `Result<T>` | `Success` (status 200) / `Failure(message, errorCode, statusCode)` | [Result.cs#L7-L37](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs#L7-L37) |

---

## API Endpoint Details

### Endpoint 1: UC-003 Search Purchase Orders

**HTTP Method:** `GET`  
**Route:** `/api/v{version}/purchase-orders` (controller route [L25](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L25), action [L79](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L79); `PurchaseOrderEndpoint` = `purchase-orders` [PurchaseOrderConstant.cs#L76](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L76); API version `1.0`)  
**Name:** "Search Purchase Orders based on specified filters" ([PurchaseOrderConstant.cs#L77](../../src/Costco.NationalApp.PurchaseOrder/Constant/PurchaseOrderConstant.cs#L77))  
**Auth:** `[Authorize]` unless `BYPASS_AUTH` is defined ([L26-L28](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L26-L28)); OAuth2 introspection (UC-010)  
**File Path:** [PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L104)

#### Request Headers

| Header | Type | Required | Example | Description |
|--------|------|----------|---------|-------------|
| `Authorization` | string | Yes (unless `BYPASS_AUTH`) | `Bearer 12345abcdef` | Bearer token |
| `Accept`, `Content-Type`, `Costco-Timestamp`, `Costco-Sending-Application`, `Costco-User-Id`, `Costco-Tracking-Id` | string | Documented as required in Swagger only ([CustomHeaderFilter.cs#L20-L56](../../src/Costco.NationalApp.PurchaseOrder.Application/Common/Filters/CustomHeaderFilter.cs#L20-L56)); not read by any code seen | see UC-013 | Documentation only |

#### Request Body Schema

```
GET /api/v1/purchase-orders?poNumber=12345&masterPONumber=&itemNumber=&buyerId=42&vendorId=&locationId=&sourceCompanyId=&poDescription=&brandDescription=&inOffset=0&inLimit=10
```

#### Request Body Model (`PurchaseOrderSearchDto`, no body; all properties bound from the query)

See Payload Schemas.

#### Response Body Schema (Success)

```json
{
  "success": true,
  "message": "Completed Purchase Order Search Operation",
  "data": [
    {
      "purchaseOrderId": 1, "purchaseOrderNumber": 1001, "poNumberMaster": null, "poDescription": "Test PO",
      "totalCost": 1200.50, "itemCount": 1, "itemNumber": 555, "quantity": 100, "poPeriod": 3, "poYear": 2026,
      "boxNumber": "B1", "paidStatus": "A", "buyer": "Buyer Name", "vendor": "Vendor Name", "sourceCompany": "Company",
      "depot": 5, "itemHyperLink": false, "brandDescription": "Brand X",
      "createdUser": "user", "createdDate": "2026-01-01T00:00:00", "modifiedUser": "user", "modifiedDate": "2026-01-02T00:00:00"
    }
  ],
  "errors": [],
  "statuscode": 200,
  "timestamp": "2026-10-09T00:00:00+00:00"
}
```
Message and 200 from [PurchaseOrdersController.cs#L160-L163](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L160-L163); member names from the DTO `JsonPropertyName` attributes; values are illustrative.

#### Response Model (`CommonResponseDto<List<PurchaseOrderDto>>`)

See Payload Schemas. Declared statuses 200, 400, 401, 204 ([L100-L103](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L100-L103)).

#### Processing Flow

1. Build the log object from the filters ([L106-L121](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L106-L121)).
2. `LogInformationAsync("Starting Purchase Order Search Operation")` ([L123](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L123)).
3. `_purchaseOrderService.SearchPurchaseOrdersAsync(dto)` ([L125](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L125)).
4. Failure branch ([L127-L146](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L127-L146)): UC-005.
5. Success: log completion ([L148-L158](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L148-L158)), `Ok(CreateSuccess(data, message, 200))` ([L160-L163](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L160-L163)).

---

## Request/Response Payload Schemas

### `PurchaseOrderSearchDto` (assembly `Costco.NationalApp.Dtos` v1.0.21, namespace `Costco.NationalApp.Dtos.DTOs.PurchaseOrder`, base `Pagination`)

| Property | .NET Type | Nullable | Query name | Binding | Validation | Default | Mapped SP parameter |
|---|---|---|---|---|---|---|---|
| `PurchaseOrderNumber` | `int?` | yes | `poNumber` | `[FromQuery]` | none | `null` | `@poNumber INT` |
| `MasterPurchaseOrderNumber` | `int?` | yes | `masterPONumber` | `[FromQuery]` | none | `null` | `@masterPONumber INT` |
| `ItemNumber` | `int?` | yes | `itemNumber` | `[FromQuery]` | none | `null` | `@itemNumber INT` |
| `BuyerId` | `int?` | yes | `buyerId` | `[FromQuery]` | none | `null` | `@buyerId INT` |
| `VendorId` | `int?` | yes | `vendorId` | `[FromQuery]` | none | `null` | `@vendorId INT` |
| `LocationId` | `long?` | yes | `locationId` | `[FromQuery]` | none | `null` | `@locationId INT` (type differs) |
| `SourceCompanyId` | `int?` | yes | `sourceCompanyId` | `[FromQuery]` | none | `null` | `@sourceCompanyId INT` |
| `PODescription` | `string` | nullable-oblivious | `poDescription` | `[FromQuery]` | none | `null` | `@poDescription NVARCHAR(255)` |
| `BrandDescription` | `string` | nullable-oblivious | `brandDescription` | `[FromQuery]` | none | `null` | `@brandDescription NVARCHAR(255)` |
| `InOffset` (from `Pagination`, namespace `...Dtos.DTOs.Common`) | `int` | no | `inOffset` | `[FromQuery]` | none | `0` | `@inOffset INT = 0` |
| `InLimit` (from `Pagination`) | `int` | no | `inLimit` | `[FromQuery]` | none | `10` | `@inLimit INT = 50` |

### `PurchaseOrderDto` (same assembly and namespace; element of the response list)

| Property | .NET Type | Nullable | JSON name | Validation (message) | Default | Mapped stored-procedure column |
|---|---|---|---|---|---|---|
| `PurchaseOrderId` | `int` | no | `purchaseOrderId` | `[Key]`, `[Required]` ("Purchase order ID is required.") | `0` | `purchaseOrderId` (`poh.PurchaseOrderId`) |
| `PurchaseOrderNumber` | `int` | no | `purchaseOrderNumber` | `[Required]` ("Purchase order number is required.") | `0` | `PurchaseOrderNumber` (`poh.PONumber`) |
| `PONumberMaster` | `int?` | yes | `poNumberMaster` | none | `null` | `PONumberMaster` (`poh.PONumberMaster`) |
| `PODescription` | `string?` | yes (annotated) | `poDescription` | `[Required]` ("PO description is required."), `[StringLength(255)]` ("PO description cannot exceed 255 characters.") | `""` | `PODescription` (`poh.Description`) |
| `TotalCost` | `decimal?` | yes | `totalCost` | `[Range(0, 9999999999.99)]` | `null` | `TotalCost` = `SUM(QtyReceived * UnitCost)` |
| `ItemCount` | `int?` | yes | `itemCount` | none | `null` | `ItemCount` = `COUNT(poid.PurchaseOrderId)` |
| `ItemNumber` | `int?` | yes | `itemNumber` | none | `null` | `ItemNumber` (single-line only) |
| `Quantity` | `int?` | yes | `quantity` | none | `null` | `Quantity` = `SUM(QtyReceived)` |
| `POPeriod` | `short?` | yes | `poPeriod` | none | `null` | `POPeriod` (`poh.POPeriod`) |
| `POYear` | `short?` | yes | `poYear` | none | `null` | `POYear` (`poh.POYear`) |
| `BoxNumber` | `string` | nullable-oblivious | `boxNumber` | `[StringLength(20)]` ("Box number cannot exceed 20 characters.") | `null` | `BoxNumber` |
| `PaidStatus` | `string` | nullable-oblivious | `paidStatus` | `[StringLength(1)]` ("Paid status must be a single character.") | `null` | `PaidStatus` |
| `Buyer` | `string` | nullable-oblivious | `buyer` | none | `null` | `Buyer` (`b.BuyerName`) |
| `Vendor` | `string` | nullable-oblivious | `vendor` | none | `null` | `Vendor` (`v.VendorName`) |
| `SourceCompany` | `string` | nullable-oblivious | `sourceCompany` | none | `null` | `SourceCompany` (`sc.SourceCompanyName`) |
| `Depot` | `short?` | yes | `depot` | none | `null` | `Depot` (`l.LocationNumber`, `int` in DB) |
| `ItemHyperLink` | `bool` | no | `itemHyperLink` | none | `false` | `ItemHyperLink` (BIT) |
| `BrandDescription` | `string` | nullable-oblivious | `brandDescription` | none | `null` | `BrandDescription` (single-line only) |
| `CreatedUser` | `string?` | yes (annotated) | `createdUser` | `[Required]` ("Created user is required."), `[StringLength(255)]` ("Created user cannot exceed 255 characters.") | `""` | `CreatedUser` (`poh.CreatedByUser`) |
| `CreatedDate` | `DateTime` | no | `createdDate` | `[Required]` ("Created date is required.") | `0001-01-01` | `CreatedDate` (`poh.CreatedUtc`) |
| `ModifiedUser` | `string` | nullable-oblivious | `modifiedUser` | `[StringLength(255)]` ("Modified user cannot exceed 255 characters.") | `null` | `ModifiedUser` (`poh.UpdatedByUser`) |
| `ModifiedDate` | `DateTime?` | yes | `modifiedDate` | none | `null` | `ModifiedDate` (`poh.UpdatedUtc`) |

The stored procedure also returns `TotalCount` (`COUNT(1) OVER()`), but `PurchaseOrderDto` has **no** matching property, so it is not exposed to callers (see UC-004).

### `CommonResponseDto<T>` (assembly `Costco.Merch.Foundation.ExceptionHandling`, namespace `...ExceptionHandling.Helpers`)

| Property | .NET Type | Nullable | JSON name | Validation | Default |
|---|---|---|---|---|---|
| `Success` | `bool` | no | `success` | none | `false` |
| `Message` | `string` | no | `message` | none | not determined |
| `Data` | `T` | yes (`T?`) | `data` | none | `default` |
| `Errors` | `List<string>` | no | `errors` | none | not determined |
| `StatusCode` | `int` | no | `statuscode` | none | `0` |
| `Timestamp` | `DateTimeOffset` | no | `timestamp` | none | `default` |

### `Result<T>` (internal, [Result.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs#L7-L37))

| Property | .NET Type | Setter | Default |
|---|---|---|---|
| `IsSuccess` | `bool` | private | `false` |
| `Data` | `T?` | private | `default` |
| `ErrorMessage` | `string` | private | `""` |
| `ErrorCode` | `string` | private | `""` |
| `StatusCode` | `int` | private | `0`; `Success` sets 200 |

### Stored procedure parameters (`usp_GetFilteredPurchaseOrders`, [DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887))

`@poNumber INT = NULL`, `@masterPONumber INT = NULL`, `@itemNumber INT = NULL`, `@buyerId INT = NULL`, `@vendorId INT = NULL`, `@locationId INT = NULL`, `@sourceCompanyId INT = NULL`, `@poDescription NVARCHAR(255) = NULL`, `@brandDescription NVARCHAR(255) = NULL`, `@inOffset INT = 0`, `@inLimit INT = 50`, `@outResult INT OUTPUT`. Parameters are added at [PurchaseOrderRepository.cs#L128-L139](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L128-L139).

---

## Database Schema & Tables

### dbo Schema - Key Objects

#### Stored procedure `dbo.usp_GetFilteredPurchaseOrders` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887))

| Table | Operation | Purpose |
|---|---|---|
| `dbo.PurchaseOrderHeaders` (`poh`) | Read | Base rows and header filters |
| `dbo.PurchaseOrderItemDetails` (`poid`) | Read (LEFT JOIN) | Item filters and totals |
| `dbo.Buyers` (`b`) | Read (LEFT JOIN) | Buyer name |
| `dbo.Vendors` (`v`) | Read (LEFT JOIN) | Vendor name |
| `dbo.SourceCompanies` (`sc`) | Read (LEFT JOIN) | Source company name |
| `dbo.Locations` (`l`) | Read (LEFT JOIN) | Depot number |

Filter predicates: `poh.PONumber = @poNumber`, `poh.PONumberMaster = @masterPONumber`, `poid.CostcoItemNumber = @itemNumber`, `poh.BuyerId`, `poh.VendorId`, `poh.LocationId`, `poh.SourceCompanyId`, `poh.Description LIKE '%'+@poDescription+'%'`, `poid.ItemDescription LIKE '%'+@brandDescription+'%'`, each guarded by `@x IS NULL OR ...`.

#### dbo.PurchaseOrderHeaders (columns read) - PK `PurchaseOrderId` ([DB document#L218](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L218))

| Column | Data Type | Nullable | Description | Use Case Relevance |
|---|---|---|---|---|
| PurchaseOrderId | int | NO | PK | Group key, join key |
| PONumber | int | NO | PO number (sequence default) | Filter and ordering |
| PONumberMaster | int | YES | Master PO | Filter |
| Description | varchar(255) | NO | PO description | LIKE filter, returned |
| POPeriod / POYear | smallint | YES | Period / year | Returned |
| BoxNumber | varchar(20) | YES | Box number | Returned |
| PaidStatus | char(1) | YES | Paid status (default 'A') | Returned |
| BuyerId / VendorId / SourceCompanyId | int | YES | FKs | Filter, join |
| LocationId | bigint | YES | FK to Locations | Filter, join |
| CreatedByUser / UpdatedByUser | varchar(255) | NO | Audit user | Returned |
| CreatedUtc / UpdatedUtc | datetime2 | NO | Audit time | Returned |

#### dbo.PurchaseOrderItemDetails (columns read) - PK `POItemDetailsId` ([DB document#L272](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L272))

| Column | Data Type | Nullable | Description | Use Case Relevance |
|---|---|---|---|---|
| PurchaseOrderId | int | NO | FK to header | Join |
| CostcoItemNumber | int | YES | Item number | Filter, single-line `ItemNumber` |
| ItemDescription | varchar(255) | YES | Item description | LIKE filter, `BrandDescription` |
| QtyReceived | int | NO | Quantity | `Quantity`, `TotalCost` |
| UnitCost | decimal | NO | Unit cost | `TotalCost` |

#### Supporting Configuration Tables

| Table | Column | Data Type | Use |
|---|---|---|---|
| `dbo.Buyers` ([L35](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L35)) | BuyerName | varchar(255) NOT NULL | `Buyer` |
| `dbo.Vendors` ([L506](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L506)) | VendorName | varchar(255) NOT NULL | `Vendor` |
| `dbo.SourceCompanies` ([L349](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L349)) | SourceCompanyName | varchar(255) NOT NULL | `SourceCompany` |
| `dbo.Locations` ([L192](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L192)) | LocationNumber | int NOT NULL | `Depot` |

---

## Code Call Flows

### Flow 1: UC-003 Search Purchase Orders By Filters

```
GET /api/v1/purchase-orders
  -> PurchaseOrdersController.SearchPurchaseOrders (PurchaseOrdersController.cs:104)
       -> ILogs.LogInformationAsync (:123)
       -> IPurchaseOrderService.SearchPurchaseOrdersAsync (:125)
            PurchaseOrderService.SearchPurchaseOrdersAsync (:72)  [call graph]
              -> ILogs.LogInformationAsync (:76)
              -> GetAll (:116) -> IPurchaseOrderRepository.GetAllPurchaseOrdersAsync
                   PurchaseOrderRepository.GetAllPurchaseOrdersAsync (:122)
                     -> IApplicationDbContext.GetDbConnection (:124), connection.Open (:125)
                     -> DynamicParameters.Add x12 (:128-:139)
                     -> FetchPurchaseOrderData (:141 -> :64) -> QueryMultiple(usp_GetFilteredPurchaseOrders) (:66)
                     -> Read<PurchaseOrderDto>().ToList() (:71)
                     -> parameters.Get<int>("@outResult") (:143); log if non-zero (:144-:146)
                     -> purchaseOrders.Any() ? Success : Failure(204) (:149-:151)
              -> ILogs.LogInformationAsync (:98)
       -> LogErrorAsync (:129) | LogInformationAsync (:158)
```

**Key Code Locations:** [SearchPurchaseOrders#L104](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L104), [GetAllPurchaseOrdersAsync#L122](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L122), [FetchPurchaseOrderData#L64](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L64).

---

## Processing Workflows

### Workflow 1: UC-003 Search Purchase Orders By Filters

1. Pipeline: rate limiter, authentication, authorization (UC-010, UC-011).
2. Query string is bound to `PurchaseOrderSearchDto`.
3. Controller and service log the start.
4. Repository runs the stored procedure with the filters and paging.
5. Procedure filters, groups, orders and pages the rows.
6. Repository returns `Success(list)`; service returns it; controller logs completion and returns 200.

Database state after: unchanged (read-only).

---

## Eligibility Rules & Business Logic

### UC-003 BR-1: Optional filters combined with AND
Each predicate has the form `(@p IS NULL OR column = @p)` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

### UC-003 BR-2: Text filters are contains-matches after trimming
`NULLIF(LTRIM(RTRIM(@x)), '')` then `LIKE '%'+@x+'%'` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

### UC-003 BR-3: Item filter matches any line
`poid.CostcoItemNumber = @itemNumber` with grouping by header; when an item filter is used, totals are computed only over the matching lines because the filter is applied before `GROUP BY`. [TODO:VERIFY:docs/NationalApp_Dev_Master_DB-Database-Document.md:confirm that TotalCost/ItemCount reflect only matching lines when itemNumber or brandDescription is supplied]

### UC-003 BR-4: Ordered by PO number
`ORDER BY PurchaseOrderNumber` ([DB document#L2887](../../docs/NationalApp_Dev_Master_DB-Database-Document.md#L2887)).

### UC-003 BR-5: Output parameter logging
A non-zero `@outResult` is logged ([PurchaseOrderRepository.cs#L143-L147](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L143-L147)).

---

## Error Handling & Exception Scenarios

### Error Response Format

`StatusCode(result.StatusCode, ApiResponseHelper.CreateError<object>(result.ErrorMessage, new List<string>{ result.ErrorCode }, result.StatusCode))` ([PurchaseOrdersController.cs#L141-L144](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L141-L144)).

### Common Error Scenarios

| Use Case | Scenario | Status | Source |
|---|---|---|---|
| UC-003 | Missing/invalid bearer token | 401 | UC-010 |
| UC-003 | No rows | 204 | UC-005 |
| UC-003 | Offset < 0 or limit <= 0 | database error 50000 / 50001 | UC-004 |
| UC-003 | Query value not convertible (for example `buyerId=abc`) | 400 from `[ApiController]` model validation | [PurchaseOrdersController.cs#L23](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs#L23) |
| UC-003 | Rate limit | 429 | UC-011 |

### Retry Logic & Circuit Breaker

Not determined from source.

### Timeout Handling

Connection timeout 30 s ([appsettings.json#L3](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json#L3)); no command timeout is passed to `QueryMultiple` ([PurchaseOrderRepository.cs#L66-L69](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L66-L69)).

---

## Performance Considerations

### Database Query Optimization

- Contains-style `LIKE '%text%'` cannot use an index seek.
- Aggregation (`GROUP BY` over joined items) runs before paging.
- The synchronous Dapper call and `connection.Open()` run inside a method returning `Task.FromResult` ([PurchaseOrderRepository.cs#L122-L153](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs#L122-L153)); the request thread is blocked for the query.

### API Response Times

Not determined from source.

### Scalability Notes

Read-only; global limiter 100 requests per minute ([ProgramExtensions.cs#L120-L131](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L120-L131)).

---

## Mermaid Sequence Diagrams

### UC-003 Search Purchase Orders By Filters - Success Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    participant Svc as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    participant DB as usp_GetFilteredPurchaseOrders
    Client->>Ctl: GET /api/v1/purchase-orders?filters
    Ctl->>Svc: SearchPurchaseOrdersAsync(dto)
    Svc->>Repo: GetAllPurchaseOrdersAsync(dto)
    Repo->>DB: EXEC (9 filters, offset, limit, @outResult)
    DB-->>Repo: PurchaseOrderDto rows
    Repo-->>Svc: Result.Success(list)
    Svc-->>Ctl: Result.Success(list)
    Ctl-->>Client: 200 list
```

### UC-003 Search Purchase Orders By Filters - Error Path

```mermaid
sequenceDiagram
    actor Client
    participant Ctl as PurchaseOrdersController
    Client->>Ctl: GET /api/v1/purchase-orders?buyerId=abc
    Ctl-->>Client: 400 model validation (framework)
```

---

## Open Implementation Questions

1. **[TODO:VERIFY]** UC-003 - `src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs`: file missing; confirm logging, null guard and failure handling.
2. **[TODO:VERIFY]** UC-003 - `PurchaseOrderSearchDto.LocationId` is `long?` while `@locationId` is `INT`: confirm overflow behaviour.
3. **[TODO:VERIFY]** UC-003 - `PurchaseOrderDto.Depot` is `short?` while `Locations.LocationNumber` is `int`: confirm no overflow in real data.
4. **[TODO:VERIFY]** UC-003 - stored procedure: totals when an item or brand filter is applied (see BR-3).
5. **[TODO:VERIFY]** UC-003 - `Costco.Merch.Foundation.ExceptionHandling`: `ApiResponseHelper` values and `ExceptionHandlingMiddleware` / `ValidationErrorMiddleware` response shapes.
