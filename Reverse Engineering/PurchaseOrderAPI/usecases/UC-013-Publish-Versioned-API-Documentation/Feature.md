# NationalBuying-Svc-PurchaseOrder - UC-013 Feature: Publish Versioned API Documentation

> Generated on: **2026-10-09 00:00 UTC**

## Executive Summary

The service publishes interactive Swagger documentation for API version 1.0, groups endpoints under "1. Authentication" and "2. Purchase Orders", documents bearer authentication, adds standard error responses and six documented request headers to every operation, and reports supported API versions in responses.

---

## UC-013 Feature: Publish Versioned API Documentation

### Feature Description

1. Swagger JSON is served at `/swagger/v1/swagger.json` and the UI at `/swagger`.
2. The purchase order controller is versioned `1.0` with the route `api/v{version}`; the auth controller is unversioned (`api/auth`).
3. Operation filters enrich each operation with headers, standard responses and parameter formats.

### Acceptance Criteria

#### UC-013-AC1: Swagger endpoints always enabled
**Given** the service is running in any environment
**When** a caller requests `/swagger` or `/swagger/v1/swagger.json`
**Then** they are served, because the `IsDevelopment` condition in `Program.cs` is commented out. The UI title is "Purchase Order Management API Documentation", models are hidden by default (`DefaultModelsExpandDepth(0)`), first-level model expansion is 1, operations are listed (`DocExpansion.List`), deep linking is on and request duration is shown.

#### UC-013-AC2: Document metadata
**Given** the Swagger document `v1`
**When** it is generated
**Then** it has title "Purchase Order Management API", version "v1.0", contact "API Support" (`apisupport@costco.com`) and a description listing "Secure Authentication" and "Purchase Order Management".

#### UC-013-AC3: Bearer security scheme
**Given** the Swagger document
**When** it is generated
**Then** it defines an HTTP `Bearer` scheme in the `Authorization` header and a global security requirement for it.

#### UC-013-AC4: Tags and ordering
**Given** the controllers `auth` and `purchaseorders`
**When** operations are grouped
**Then** tags are "1. Authentication" and "2. Purchase Orders" (with descriptions "Endpoints for authentication and token management." and "Endpoints for managing purchase orders."), ordered with prefixes `1_` and `2_` (others `9_`) followed by the action name.

#### UC-013-AC5: Six documented headers on every operation
**Given** any operation
**When** the Swagger document is built
**Then** `Accept`, `Content-Type`, `Costco-Timestamp`, `Costco-Sending-Application`, `Costco-User-Id` and `Costco-Tracking-Id` are listed as required header parameters with example values; the service code does not read or enforce them.

#### UC-013-AC6: Standard responses added
**Given** an operation
**When** `SwaggerDefaultValues` runs
**Then** responses for 400, 401, 403, 204 (described as "Not Found"), 429 and 500 are added with JSON examples when the operation has no content for that code.

#### UC-013-AC7: Parameter formatting
**Given** operation parameters
**When** formatted
**Then** names ending in `id` get the description "Unique identifier" when empty, names ending in `code` get "Unique code identifier", integer schemas get format `int32` and number schemas get format `decimal`; all parameters are described in camelCase.

#### UC-013-AC8: API versioning
**Given** the API versioning configuration
**When** a request is processed
**Then** the default version is 1.0, a missing version is assumed to be the default, and supported versions are reported in response headers (`ReportApiVersions = true`).

#### UC-013-AC9: XML comments
**Given** the generated `Costco.NationalApp.PurchaseOrder.Api.xml` exists next to the assembly
**When** the Swagger document is generated
**Then** XML comments are included.

---

## Technical Notes & Considerations

### Architecture & Integration Points

Configuration in [ProgramExtensions.cs#L40-L49](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L40-L49) (versioning, API explorer), [L149-L214](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs#L149-L214) (Swagger), [Program.cs#L27-L40](../../src/Costco.NationalApp.PurchaseOrder/Program.cs#L27-L40) (UI).

### Exception Scenarios

None.

### Data Model Relationships

```
Not applicable.
```

### Configuration & Settings

All values are hard-coded in `PurchaseOrderConstant` and `ApplicationConstant`.

---

## Open Items

1. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Program.cs:Swagger exposed in every environment (IsDevelopment guard commented out)]
2. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder.Application/Common/Filters/CustomHeaderFilter.cs:documented required headers are not enforced and not CORS-allowed]
3. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/SwaggerFilters/SwaggerDefaultValues.cs:204 is described as "Not Found"; the 429 example is JSON while the implementation returns plain text]
4. [TODO:VERIFY:src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs:auth route is unversioned]

---

## Glossary

| Term | Definition |
|------|-----------|
| **Swagger / OpenAPI** | Machine- and human-readable API description |
| **API version 1.0** | Version declared on the purchase order controller |
