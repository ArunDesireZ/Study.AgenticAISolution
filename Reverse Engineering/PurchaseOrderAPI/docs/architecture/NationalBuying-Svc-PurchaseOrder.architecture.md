# Architecture: NationalBuying-Svc-PurchaseOrder

| Field | Value |
|---|---|
| Solution | NationalBuying-Svc-PurchaseOrder |
| SLN Path | NationalBuying-Svc-PurchaseOrder.sln |
| Generated | 2026-10-08 |
| SOP Version | v2.0 |
| Status | DRAFT — pending RE/SA verification |
| Reviewer | [TODO: Architect/Tech Lead name] |

⚠️ **DRAFT NOTICE**: This document was generated during Phase 0 Day-Zero inventory. All `[TODO]` and `[NOT FOUND]` markers must be resolved before this document is used as a grounding anchor for Phase 2 use-case analysis.

> Note: This solution name has a single entry in [docs/dependency-graphs/PurchaseOrderAPI_specs.json](../dependency-graphs/PurchaseOrderAPI_specs.json) and a single cluster in [docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot](../dependency-graphs/PurchaseOrderAPI_dependency_graph.dot) — no duplicate warning applies.

> **Output-path override**: The generator script ([python/generate_architecture_prompts.py](../../python/generate_architecture_prompts.py)) and its template embed an older output location. Per explicit instruction, this document is saved to `docs/architecture/` and the generated prompt is filed in `docs/architecture-prompt/`, not the path the prompt text otherwise suggests.

## 1. Solution Overview

The solution owns the **Purchase Order** domain of the National Buying System (NBS/OMS platform): searching purchase orders and retrieving full purchase-order detail (header, memo, payment, line items), exposed via `PurchaseOrdersController` (source: [src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs)) and the `Costco.NationalApp.PurchaseOrder.*` namespace used throughout `src/`. The project layout — `Costco.NationalApp.PurchaseOrder.Api` → `Application` → `Domain`, with `Infrastructure` depending on `Application`+`Domain` — matches a **layered / Clean-Architecture-style** dependency direction confirmed from the csproj `ProjectReference` elements (no project references the Api project, and Domain has zero project references). There is no separate Query project and no MediatR package, so this is **not** a CQRS/Mediator implementation. Primary communication is synchronous HTTP (ASP.NET Core Web API, `Microsoft.NET.Sdk.Web`, source: [src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj](../../src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj)) backed by SQL Server, accessed through Dapper stored-procedure calls (`PackageReference Dapper`, source: [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj)) over an EF Core `DbContext` connection (`Microsoft.EntityFrameworkCore.SqlServer`).

### Architectural style determination

| Check | Result | Evidence |
|---|---|---|
| MediatR present in Application/Query | No | No `MediatR` `PackageReference` in [src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj](../../src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj) |
| Separate Query project | No | Solution has only Api/Application/Domain/Infrastructure/UnitTests projects (NationalBuying-Svc-PurchaseOrder.sln) |
| API + Application + Infrastructure + Domain layout | Yes | `NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.{Api,Application,Domain,Infrastructure}` nodes in [docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot](../dependency-graphs/PurchaseOrderAPI_dependency_graph.dot) lines 7–10 |
| MethodBoundaryAspect.Fody present | No | Not found in any of the five csproj files read |
| HTTP-only communication | Yes | `Microsoft.NET.Sdk.Web` + `AddControllers()` in [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs); no MSMQ/Event Hubs/Pub-Sub package references found in any csproj |

**Style:** Layered / Clean-Architecture-style synchronous Web API (no CQRS/Mediator, no AOP).

## 2. Component Breakdown

### NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api

**2a. Architectural Role** — Presentation / API host layer — hosts controllers, middleware, DI composition root (source: [src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj](../../src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj), SDK `Microsoft.NET.Sdk.Web`). References `Application`, `Domain`, `Infrastructure` project refs in the same csproj.

**2b. Responsibility Boundary**

| Folder | Responsibility | Path |
|---|---|---|
| /Controllers | HTTP route handlers (`PurchaseOrdersController`, `AuthController`) | [src/Costco.NationalApp.PurchaseOrder/Controllers](../../src/Costco.NationalApp.PurchaseOrder/Controllers) |
| /SwaggerFilters | Swagger/OpenAPI customization (`CustomHeaderFilter`, `SwaggerDefaultValues`, `SwaggerTagConfig`) | [src/Costco.NationalApp.PurchaseOrder/SwaggerFilters](../../src/Costco.NationalApp.PurchaseOrder/SwaggerFilters) |
| /Constant | API-layer constants (route/header/cache keys) | [src/Costco.NationalApp.PurchaseOrder/Constant](../../src/Costco.NationalApp.PurchaseOrder/Constant) |
| /Handlers | Application use-case handlers | [NOT FOUND] |
| Program.cs / ProgramExtensions.cs | Composition root: DI registration, security, Swagger, middleware pipeline | [src/Costco.NationalApp.PurchaseOrder/Program.cs](../../src/Costco.NationalApp.PurchaseOrder/Program.cs), [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs) |

**2c. Key Public Contracts**

| Interface / Abstract Class | File Path |
|---|---|
| [TODO: no public interfaces found in this project — verify manually] | — |

---

### NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application

**2a. Architectural Role** — Application/service layer — orchestrates use cases between the Api and Domain/Infrastructure (source: [src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj](../../src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj), SDK `Microsoft.NET.Sdk`). Only project reference is `Domain`.

**2b. Responsibility Boundary**

| Folder | Responsibility | Path |
|---|---|---|
| /Services | Application service implementation (`PurchaseOrderService`) | [src/Costco.NationalApp.PurchaseOrder.Application/Services](../../src/Costco.NationalApp.PurchaseOrder.Application/Services) |
| /Interfaces | Application-layer contracts (`IPurchaseOrderService`, `IApplicationDbContext`) | [src/Costco.NationalApp.PurchaseOrder.Application/Interfaces](../../src/Costco.NationalApp.PurchaseOrder.Application/Interfaces) |
| /Common/Filters | Cross-cutting filter(s) referenced by Api middleware (`ValidationErrorMiddleware` usage in [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs)) | [src/Costco.NationalApp.PurchaseOrder.Application/Common](../../src/Costco.NationalApp.PurchaseOrder.Application/Common) |
| /Validation | [TODO: folder present but empty — verify intended contents] | [src/Costco.NationalApp.PurchaseOrder.Application/Validation](../../src/Costco.NationalApp.PurchaseOrder.Application/Validation) |
| /Extensions | [TODO: folder present but empty — verify intended contents] | [src/Costco.NationalApp.PurchaseOrder.Application/Extensions](../../src/Costco.NationalApp.PurchaseOrder.Application/Extensions) |
| DependencyInjection.cs | `AddApplication()` DI registration extension | [src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs) |

**2c. Key Public Contracts**

| Interface / Abstract Class | File Path |
|---|---|
| `IPurchaseOrderService` | [src/Costco.NationalApp.PurchaseOrder.Application/Interfaces/IPurchaseOrderService.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/Interfaces/IPurchaseOrderService.cs) |
| `IApplicationDbContext` | [src/Costco.NationalApp.PurchaseOrder.Application/Interfaces/IApplicationDbContext.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/Interfaces/IApplicationDbContext.cs) |

---

### NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain

**2a. Architectural Role** — Domain/core layer — zero project references, lowest layer in the dependency graph (source: [src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj](../../src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj), SDK `Microsoft.NET.Sdk`). Depends only on the external `Costco.NationalApp.Dtos` package and `Microsoft.AspNetCore.Http.Abstractions`.

**2b. Responsibility Boundary**

| Folder | Responsibility | Path |
|---|---|---|
| /Models | Generic result wrapper (`Result<T>`) | [src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs) |
| /Interfaces | Repository contract (`IPurchaseOrderRepository`) | [src/Costco.NationalApp.PurchaseOrder.Domain/Interfaces/IPurchaseOrderRepository.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Interfaces/IPurchaseOrderRepository.cs) |
| /Enums | `FreightPaymentEnum` | [src/Costco.NationalApp.PurchaseOrder.Domain/Enums/Enums.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Enums/Enums.cs) |
| /Constants | `ErrorKeys` | [src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Constants/ErrorKeys.cs) |
| /Common | [TODO: folder present but empty — verify intended contents] | [src/Costco.NationalApp.PurchaseOrder.Domain/Common](../../src/Costco.NationalApp.PurchaseOrder.Domain/Common) |

**2c. Key Public Contracts**

| Interface / Abstract Class | File Path |
|---|---|
| `IPurchaseOrderRepository` | [src/Costco.NationalApp.PurchaseOrder.Domain/Interfaces/IPurchaseOrderRepository.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Interfaces/IPurchaseOrderRepository.cs) |

---

### NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure

**2a. Architectural Role** — Infrastructure/persistence layer — implements `Domain` repository contracts and the `Application` DbContext abstraction (source: [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj), SDK `Microsoft.NET.Sdk`). References `Application` and `Domain`.

**2b. Responsibility Boundary**

| Folder | Responsibility | Path |
|---|---|---|
| /Persistence | EF Core `DbContext` (`ApplicationDbContext`) | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Persistence/ApplicationDbContext.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Persistence/ApplicationDbContext.cs) |
| /Repositories | Dapper-based repository implementation (`PurchaseOrderRepository`) | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs) |
| /Constant | Stored-procedure names and parameter keys (`InfraStructureConstant`) | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Constant/InfraStructureConstant.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Constant/InfraStructureConstant.cs) |
| DependencyInjection.cs | `AddInfrastructure()`: DbContext + repository registration | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs) |

**2c. Key Public Contracts**

| Interface / Abstract Class | File Path |
|---|---|
| [TODO: no new public interfaces declared in this project — it implements `IPurchaseOrderRepository` (Domain) and `IApplicationDbContext` (Application) — verify manually] | — |

---

### NationalBuying-Svc-PurchaseOrder.UnitTests

**2a. Architectural Role** — Test project — xUnit test suite (source: [UnitTests/UnitTests.csproj](../../UnitTests/UnitTests.csproj), `IsTestProject=true`). References all four other projects.

**2b. Responsibility Boundary**

| Folder | Responsibility | Path |
|---|---|---|
| /Api/Controllers | Controller tests (`AuthControllerTests`, `PurchaseOrdersControllerTests`) | [UnitTests/Api/Controllers](../../UnitTests/Api/Controllers) |
| /Api/Startup, /Api/Swagger | Startup/Swagger configuration tests | [UnitTests/Api](../../UnitTests/Api) |
| /Application/Services | `PurchaseOrderService` tests | [UnitTests/Application/Services](../../UnitTests/Application/Services) |
| /Application/Filters | Filter tests | [UnitTests/Application/Filters](../../UnitTests/Application/Filters) |
| /Infrastructure | `ApplicationDbContextTests`, `PurchaseOrderRepositoryTests` | [UnitTests/Infrastructure](../../UnitTests/Infrastructure) |
| TestBase.cs, /TestHelpers, /Common | Shared test fixtures and helpers | [UnitTests/TestBase.cs](../../UnitTests/TestBase.cs) |

**2c. Key Public Contracts**

| Interface / Abstract Class | File Path |
|---|---|
| [TODO: test project — no production contracts expected] | — |

## 3. Internal Interaction Map

Project-to-project edges only, confirmed from `ProjectReference` entries in each csproj and matching solid (`steelblue`) edges in [docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot](../dependency-graphs/PurchaseOrderAPI_dependency_graph.dot) lines 32–34, 51, 66–67.

```mermaid
graph LR
    Api[Costco.NationalApp.PurchaseOrder.Api]
    App[Costco.NationalApp.PurchaseOrder.Application]
    Domain[Costco.NationalApp.PurchaseOrder.Domain]
    Infra[Costco.NationalApp.PurchaseOrder.Infrastructure]
    Tests[UnitTests]

    Api -->|references| App
    Api -->|references| Domain
    Api -->|references| Infra
    App -->|references| Domain
    Infra -->|references| App
    Infra -->|references| Domain
    Tests -->|references| Api
    Tests -->|references| App
    Tests -->|references| Domain
    Tests -->|references| Infra
```

## 4. External System Interactions

| System | Direction | Detected Via | Projects Involved | Verified Queue / Endpoint / Connection String |
|---|---|---|---|---|
| SQL Server (Azure SQL `NPODATA`) | Outbound (read) | `Microsoft.EntityFrameworkCore.SqlServer` + `Dapper` (source: [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj)) | Infrastructure | `ConnectionStrings:DefaultConnection` in [src/Costco.NationalApp.PurchaseOrder/appsettings.json](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json) → `Server=tcp:sqldb-nbs-westus2-adt.database.windows.net,1433;Initial Catalog=NPODATA` |
| Upstream HTTP client (OAuth2 introspection) | Outbound | `Cnblogs.IdentityModel.AspNetCore.OAuth2Introspection` + `AddOAuth2IntrospectionAuthentication` (source: [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs)) | Api | `OAuth:IntrospectionEndpoint` in [src/Costco.NationalApp.PurchaseOrder/appsettings.json](../../src/Costco.NationalApp.PurchaseOrder/appsettings.json) → `https://loginnp.costco.com/as/introspect.oauth2` |
| Caller / API client | Inbound | `AddControllers()` HTTP endpoints (source: [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs)) | Api | `api/v{version}` routes, e.g. `PurchaseOrdersController` (source: [src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs)) |
| MSMQ / Event Hubs / Pub-Sub | — | [TODO: no package or config evidence found for any messaging system — not present in this solution] | — | — |

```mermaid
graph TD
    Client[API Client] -->|HTTP api/v1| Api[Costco.NationalApp.PurchaseOrder.Api]
    Api -->|OAuth2 introspection| OAuthIntrospect[loginnp.costco.com introspection endpoint]
    Api --> App[Application]
    App --> Infra[Infrastructure]
    Infra -->|TDS / stored procedures| SqlServer[(Azure SQL Server: NPODATA)]
```

## 5. Data Flow and Control Flow

**Primary flow: Search Purchase Orders**
Entry point: `PurchaseOrdersController.SearchPurchaseOrders` (source: [src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs))

```mermaid
sequenceDiagram
    participant Client
    participant Controller as PurchaseOrdersController
    participant Service as PurchaseOrderService
    participant Repo as PurchaseOrderRepository
    participant DB as SQL Server (usp_GetFilteredPurchaseOrders)

    Client->>Controller: GET /api/v1/purchase-orders?filters
    Controller->>Service: SearchPurchaseOrdersAsync(purchaseOrderSearchDto)
    Service->>Repo: GetAllPurchaseOrdersAsync(request)
    Repo->>DB: QueryMultiple(usp_GetFilteredPurchaseOrders)
    DB-->>Repo: PurchaseOrderDto rows + @outResult
    Repo-->>Service: Result<List<PurchaseOrderDto>>
    Service-->>Controller: Result<List<PurchaseOrderDto>>
    Controller-->>Client: 200 OK CommonResponseDto<PurchaseOrderDto> (or error status from Result)
```

Both the controller (source: [src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs)) and the service (source: [src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs)) and the repository (source: [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs)) are verified. The stored procedure `usp_GetFilteredPurchaseOrders` is confirmed to exist in [docs/NationalApp_Dev_Master_DB-Database-Document.md](../NationalApp_Dev_Master_DB-Database-Document.md) (line 2887).

A second flow, `GetPurchaseOrderAsync` → `GetPurchaseOrderByPONumberAsync` → `usp_GetPurchaseOrderFullDetails`, follows the identical path through the same three classes (source: [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs), constant `USP_GetPurchaseOrderByPONumber = "usp_GetPurchaseOrderFullDetails"` in [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Constant/InfraStructureConstant.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Constant/InfraStructureConstant.cs)); confirmed present in [docs/NationalApp_Dev_Master_DB-Database-Document.md](../NationalApp_Dev_Master_DB-Database-Document.md) (line 4721, as `usp_GetPurchaseOrderFullDetails`).

## 6. Key Services and Integration Points

| Class / Interface | Project | File Path | Role | Calls Into |
|---|---|---|---|---|
| `PurchaseOrdersController` | Api | [src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/PurchaseOrdersController.cs) | HTTP entry point for PO search | `IPurchaseOrderService` |
| `AuthController` | Api | [src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs](../../src/Costco.NationalApp.PurchaseOrder/Controllers/AuthController.cs) | Issues JWT tokens for client-credential auth | `IConfiguration` (OAuth section) |
| `IPurchaseOrderService` / `PurchaseOrderService` | Application | [src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/Services/PurchaseOrderService.cs) | Orchestrates search/detail use cases, wraps results in `Result<T>` | `IPurchaseOrderRepository` |
| `IApplicationDbContext` / `ApplicationDbContext` | Application / Infrastructure | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Persistence/ApplicationDbContext.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Persistence/ApplicationDbContext.cs) | EF Core context; exposes raw `DbConnection` for Dapper | SQL Server |
| `IPurchaseOrderRepository` / `PurchaseOrderRepository` | Domain / Infrastructure | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Repositories/PurchaseOrderRepository.cs) | Executes stored procedures via Dapper | `usp_GetFilteredPurchaseOrders`, `usp_GetPurchaseOrderFullDetails` |

## 7. Dependency Injection Registration

Entry point file(s) read: [src/Costco.NationalApp.PurchaseOrder/Program.cs](../../src/Costco.NationalApp.PurchaseOrder/Program.cs), [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs), [src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs), [src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs)

| Interface | Implementation | Lifetime | Registered In |
|---|---|---|---|
| `IPurchaseOrderService` | `PurchaseOrderService` | Scoped | [src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Application/DependencyInjection.cs) (`AddScoped<IPurchaseOrderService, PurchaseOrderService>()`) |
| `IPurchaseOrderRepository` | `PurchaseOrderRepository` | Scoped | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs) (`AddScoped<IPurchaseOrderRepository, PurchaseOrderRepository>()`) |
| `IApplicationDbContext` | `ApplicationDbContext` (resolved from the registered `ApplicationDbContext`) | Scoped | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs) (`AddScoped<IApplicationDbContext>(provider => provider.GetRequiredService<ApplicationDbContext>())`) |
| `ApplicationDbContext` | — (EF Core DbContext) | Scoped (EF Core default via `AddDbContext`) | [src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs) (`AddDbContext<ApplicationDbContext>(...)`) |

Application and Infrastructure registration are wired together in the composition root via `builder.Services.AddApplication().AddInfrastructure(builder.Configuration)` (source: [src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs](../../src/Costco.NationalApp.PurchaseOrder/ProgramExtensions.cs)). `Scrutor` is referenced by the Infrastructure csproj (source: [src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj)) but no `Scan(...)` assembly-scanning call was found in [src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs](../../src/Costco.NationalApp.PurchaseOrder.Infrastructure/DependencyInjection.cs) — [TODO: verify whether Scrutor scanning is used elsewhere or is an unused reference].

AOP: Not applicable — `MethodBoundaryAspect.Fody` is not referenced in any csproj.

## 8. Architecture Decision Notes

| Indicator | Present? | Evidence / Note |
|---|---|---|
| Nullable reference types | Per project: Api = enable, Application = enable, Domain = enable, Infrastructure = enable, UnitTests = enable | All five csproj files (`<Nullable>enable</Nullable>`) |
| CQRS / MediatR | No | No `MediatR` package in any csproj; `PurchaseOrderService` is a direct service class, not request/handler pairs |
| Functional (CSharpFunctionalExtensions) | No | Not referenced in any csproj; `Result<T>` is a custom hand-rolled type in [src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs](../../src/Costco.NationalApp.PurchaseOrder.Domain/Models/Result.cs) |
| BizTalk | No | No `.btproj` or `Microsoft.BizTalk.*` reference found |
| Enterprise Library | No | Not referenced in any csproj |
| MSMQ | No | [TODO: no queue names found in any appsettings file — not present in this solution] |
| Test projects | Yes | `UnitTests` — framework: xUnit (`PackageReference Include="xunit"` in [UnitTests/UnitTests.csproj](../../UnitTests/UnitTests.csproj)) |
| Duplicate solution entry | No | Single entry confirmed in [docs/dependency-graphs/PurchaseOrderAPI_specs.json](../dependency-graphs/PurchaseOrderAPI_specs.json) and single cluster in [docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot](../dependency-graphs/PurchaseOrderAPI_dependency_graph.dot) |
| Compilation symbol `BYPASS_AUTH` | Yes | `<DefineConstants>BYPASS_AUTH</DefineConstants>` in [src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj](../../src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj); disables `[Authorize]` on `PurchaseOrdersController` when defined — [TODO: confirm this symbol is not defined in the production build configuration] |

## Verification Checklist

### Section 1
- [ ] None — all style-determination rows cite verified evidence.

### Section 2
- [ ] `[TODO: no public interfaces found in this project — verify manually]` (Api, 2c) — confirm no public contracts are intentionally exposed from the Api project.
- [ ] `[NOT FOUND]` for `/Handlers` folder (Api, 2b) — confirm no application-handler folder exists under the Api project.
- [ ] `[TODO: folder present but empty — verify intended contents]` for Application `/Validation` (2b) — confirm whether validation logic was planned here or lives elsewhere (e.g., DataAnnotations on DTOs).
- [ ] `[TODO: folder present but empty — verify intended contents]` for Application `/Extensions` (2b) — confirm intended future contents.
- [ ] `[TODO: folder present but empty — verify intended contents]` for Domain `/Common` (2b) — confirm intended future contents.
- [ ] `[TODO: no new public interfaces declared in this project — verify manually]` (Infrastructure, 2c) — confirm `PurchaseOrderRepository`/`ApplicationDbContext` are the only infra-layer types and no additional contracts exist.
- [ ] `[TODO: test project — no production contracts expected]` (UnitTests, 2c) — confirm no shared test contracts need separate documentation.

### Section 3
- [ ] None — all edges verified against csproj `ProjectReference` entries and the `.dot` graph's solid `steelblue` edges.

### Section 4
- [ ] `[TODO: no package or config evidence found for any messaging system — not present in this solution]` — confirm with the team that this solution genuinely has no MSMQ/Event Hubs/Pub-Sub integration.

### Section 5
- [ ] None — both flows verified end-to-end through controller → service → repository → stored procedure, cross-checked against the DB document.

### Section 6
- [ ] None — all rows cite verified classes and file paths.

### Section 7
- [ ] `[TODO: verify whether Scrutor scanning is used elsewhere or is an unused reference]` — confirm whether the `Scrutor` package reference in Infrastructure is active (no `Scan(...)` call found) or dead.

### Section 8
- [ ] `[TODO: no queue names found in any appsettings file — not present in this solution]` — confirm MSMQ is genuinely absent.
- [ ] `[TODO: confirm this symbol is not defined in the production build configuration]` — verify `BYPASS_AUTH` is not set in Release/production builds, since it disables `[Authorize]` on `PurchaseOrdersController`.

**Totals:** 11 TODO markers, 1 NOT FOUND marker.
