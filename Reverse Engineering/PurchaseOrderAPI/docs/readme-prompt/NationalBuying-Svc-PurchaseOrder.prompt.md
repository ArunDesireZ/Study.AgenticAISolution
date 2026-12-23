# Prompt: Generate Module README.md per Project 
## Context

## STRICT GROUNDING RULES — NON-NEGOTIABLE

- ONLY assert facts traceable to: a file path, class name, method name, SQL column,
  SP name, config key, or XSD field present in the provided inputs or workspace files.
- If you cannot find evidence for a claim, write:
    [TODO:VERIFY:{path}:{what to check}]
- Do NOT infer or complete patterns from general .NET / SQL / OMS knowledge.
- Do NOT use training knowledge about how systems "typically" work.
- A blank section with a TODO is better than a filled section with unverified content.
---


You are a senior .NET reverse engineer performing a Day-Zero codebase inventory
for the OMS platform. Your task is to generate a README.md file for each project
inside the solution described below. Follow ONLY the instructions in this prompt.
Do not assume or hallucinate any information beyond the provided inputs and the
actual source files you can read in this workspace.

---

### INPUT DATA

**Solution name:** NationalBuying-Svc-PurchaseOrder
  

**Solution file path:** ..\NationalBuying-Svc-PurchaseOrder.sln
  
**Database schema file path:** C:\Users\2440890\Downloads\PurchaseOrderAPI 1\PurchaseOrderAPI\docs\NationalApp_Dev_Master_DB-Database-Document.md

**Projects in this solution:**

| Project | ProjectId | csproj path | SDK | TargetFramework | ProjectRefs | NuGet Packages |
|---------|-----------|-------------|-----|----------------|-------------|----------------|
| UnitTests | NationalBuying-Svc-PurchaseOrder.UnitTests | ..\UnitTests\UnitTests.csproj | Microsoft.NET.Sdk | net8.0 | Costco.NationalApp.PurchaseOrder.Application.csproj, Costco.NationalApp.PurchaseOrder.Domain.csproj, Costco.NationalApp.PurchaseOrder.Infrastructure.csproj, Costco.NationalApp.PurchaseOrder.Api.csproj | AutoFixture.AutoMoq, coverlet.collector, Microsoft.NET.Test.Sdk, Moq, ReportGenerator, xunit, xunit.runner.visualstudio, Microsoft.EntityFrameworkCore.InMemory |
| Costco.NationalApp.PurchaseOrder.Api | NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api | ..\src\Costco.NationalApp.PurchaseOrder\Costco.NationalApp.PurchaseOrder.Api.csproj | Microsoft.NET.Sdk.Web | net8.0 | Costco.NationalApp.PurchaseOrder.Application.csproj, Costco.NationalApp.PurchaseOrder.Domain.csproj, Costco.NationalApp.PurchaseOrder.Infrastructure.csproj | Asp.Versioning.Mvc, Cnblogs.IdentityModel.AspNetCore.OAuth2Introspection, Costco.Merch.Foundation.AuthConfig, Costco.Merch.Foundation.Cache, Costco.Merch.Foundation.ExceptionHandling, Costco.Merch.Foundation.Logger, Swashbuckle.AspNetCore, Swashbuckle.AspNetCore.Annotations |
| Costco.NationalApp.PurchaseOrder.Application | NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application | ..\src\Costco.NationalApp.PurchaseOrder.Application\Costco.NationalApp.PurchaseOrder.Application.csproj | Microsoft.NET.Sdk | net8.0 | Costco.NationalApp.PurchaseOrder.Domain.csproj | Costco.Merch.Foundation.ExceptionHandling, Costco.Merch.Foundation.Logger, Dapper, Microsoft.EntityFrameworkCore, Microsoft.EntityFrameworkCore.Relational, Swashbuckle.AspNetCore.SwaggerGen |
| Costco.NationalApp.PurchaseOrder.Domain | NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain | ..\src\Costco.NationalApp.PurchaseOrder.Domain\Costco.NationalApp.PurchaseOrder.Domain.csproj | Microsoft.NET.Sdk | net8.0 | (none) | Costco.NationalApp.Dtos, Microsoft.AspNetCore.Http.Abstractions |
| Costco.NationalApp.PurchaseOrder.Infrastructure | NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure | ..\src\Costco.NationalApp.PurchaseOrder.Infrastructure\Costco.NationalApp.PurchaseOrder.Infrastructure.csproj | Microsoft.NET.Sdk | net8.0 | Costco.NationalApp.PurchaseOrder.Application.csproj, Costco.NationalApp.PurchaseOrder.Domain.csproj | Costco.Merch.Foundation.Cache, Dapper, Microsoft.EntityFrameworkCore, Microsoft.EntityFrameworkCore.SqlServer, Microsoft.EntityFrameworkCore.Relational, Microsoft.Extensions.DependencyInjection.Abstractions, Scrutor |

**Dependency graph edges for this solution** (extracted from `solution_project_dependency_graph`):

"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "pkg_AutoFixture.AutoMoq" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "pkg_coverlet.collector" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "pkg_Microsoft.NET.Test.Sdk" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> pkg_Moq [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> pkg_ReportGenerator [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> pkg_xunit [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "pkg_xunit.runner.visualstudio" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.UnitTests" -> "pkg_Microsoft.EntityFrameworkCore.InMemory" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Asp.Versioning.Mvc" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Cnblogs.IdentityModel.AspNetCore.OAuth2Introspection" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Costco.Merch.Foundation.AuthConfig" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Costco.Merch.Foundation.Cache" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Costco.Merch.Foundation.ExceptionHandling" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Costco.Merch.Foundation.Logger" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Swashbuckle.AspNetCore" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Api" -> "pkg_Swashbuckle.AspNetCore.Annotations" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> "pkg_Costco.Merch.Foundation.ExceptionHandling" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> "pkg_Costco.Merch.Foundation.Logger" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> pkg_Dapper [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> "pkg_Microsoft.EntityFrameworkCore" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> "pkg_Microsoft.EntityFrameworkCore.Relational" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" -> "pkg_Swashbuckle.AspNetCore.SwaggerGen" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain" -> "pkg_Costco.NationalApp.Dtos" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain" -> "pkg_Microsoft.AspNetCore.Http.Abstractions" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Application" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Domain" [color=steelblue]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "pkg_Costco.Merch.Foundation.Cache" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> pkg_Dapper [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "pkg_Microsoft.EntityFrameworkCore" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "pkg_Microsoft.EntityFrameworkCore.SqlServer" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "pkg_Microsoft.EntityFrameworkCore.Relational" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> "pkg_Microsoft.Extensions.DependencyInjection.Abstractions" [color=green style=dotted]
"NationalBuying-Svc-PurchaseOrder.Costco.NationalApp.PurchaseOrder.Infrastructure" -> pkg_Scrutor [color=green style=dotted]

---

### TASK

For **each project** listed in the table above, generate a `<project-name>.README.md` file placed
at RE_Analysis/learning-docs/readme/<solution-name> folder following the structure and content guidelines below.

Each README.md must contain exactly the following sections, in this order:

---

#### 1. Module Purpose and Functional Responsibility

- State what this project does in 2–4 sentences.
- Infer the functional role from:
  - The project name and its position in the Clean Architecture layers
    (API = HTTP entry point / host; Application = use-cases / orchestration;
     Infrastructure = external integrations / persistence; Core = domain models / interfaces)
  - The NuGet packages present (e.g. Swashbuckle → REST API, Google.Cloud.PubSub → pub/sub messaging,
    Google.Cloud.EntityFrameworkCore.Spanner → Cloud Spanner persistence)
  - The solution name (e.g. OMS.Address → address management domain)
- **Do not claim specific class names, method names, or business rules you have not
  verified by reading actual source files in this workspace.**
- If you are uncertain about a detail, write: `[TODO: verify by reading <folder>]`

#### 2. Entry Points

Depending on the project type, list:

- **API project (SDK = Microsoft.NET.Sdk.Web):**
  Search this project's folder for all controller classes
  (files matching `*Controller.cs`, classes inheriting `: ControllerBase` or `: Controller`).
  List each controller, its route prefix if declared (look for `[Route(...)]`), and a
  one-line description of its responsibility.
  If Swashbuckle is present, note: "Swagger UI available at `/swagger`."
  If no controllers are found, write: `[TODO: no controllers found — verify entry points manually]`

- **Application project:**
  List command/query handlers if CQRS pattern is in use
  (look for classes implementing `IRequestHandler`, `ICommandHandler`, or similar).
  Otherwise list public service classes that act as orchestrators.
  If none are found: `[TODO: verify orchestration entry points]`

- **Infrastructure project:**
  List external integration points: repository implementations, Pub/Sub publishers/subscribers,
  EF DbContext classes, HTTP clients.

- **Core project:**
  List the primary domain interfaces and models (interfaces, abstract classes, enums).

For all: include the **relative file path** next to every entry you list.
If GitHub Copilot cannot find a file, mark it `[NOT FOUND — manual verification required]`.

#### 3. Build and Run Instructions

Generate this section from facts only:

### Prerequisites
- .NET SDK matching `{{TargetFramework}}`

### Restore & Build
```bash
dotnet restore {{csproj_path_or_btproj_path}}
dotnet build {{csproj_path_or_btproj_path}}
```

### Run (API projects only)
```bash
dotnet run --project {{csproj_path_or_btproj_path}}
```

### Run Tests (Test projects only — IsTestProject = true)
```bash
dotnet test {{csproj_path_or_btproj_path}}
```

If `IsTestProject` is null or false, omit the test section.
If this is not an API project (SDK ≠ Microsoft.NET.Sdk.Web), omit the Run section.

#### 4. Internal Project Dependencies

List the `ProjectRefs` from the table. For each one, state:
- The referenced project name
- Its role in the architecture (infer from name: Core = domain, Application = use-cases, Infrastructure = data/integration)

Format as a bullet list.

#### 5. External NuGet Package Dependencies

Group the packages from the table into these categories:

| Category              | Packages to look for                                                                 |
|-----------------------|--------------------------------------------------------------------------------------|
| Web / API Framework   | Microsoft.NET.Sdk.Web, Swashbuckle.AspNetCore                                        |
| Messaging             | Google.Cloud.PubSub.V1, Google.Apis.Pubsub.v1                                       |
| Persistence           | Google.Cloud.EntityFrameworkCore.Spanner, Google.Cloud.BigQuery.V2                  |
| Resilience            | Microsoft.Extensions.Http.Polly, Polly                                               |
| Logging / Observability | Serilog.AspNetCore, Serilog.Settings.Configuration, OMS.Observability              |
| AOP / Cross-cutting   | MethodBoundaryAspect.Fody, Fody                                                      |
| Internal OMS Shared   | OMS.CommonContract, OMS.Util, OMS.TaskExecutor, OMS.AuditLib                        |
| Configuration / DI    | Microsoft.Extensions.Configuration, Microsoft.Extensions.Options, Microsoft.Extensions.DependencyInjection |
| Other                 | Everything else                                                                       |

List each package under its category. Do not invent descriptions — only use package names.

#### 6. Data Access Pattern

Determine the data access pattern used by this project from the NuGet packages and any DbContext or repository classes you find.

State the pattern explicitly.  

This field is required by the SOP to prevent GitHub Copilot from misidentifying
ORM-generated vs. hand-written SQL in later analysis phases.

---

### OUTPUT FORMAT

- Produce one fenced markdown code block per project, preceded by a header line:
  `## README for: <ProjectId> → <project_folder>.README.md`
- After all READMEs, append a **Verification Checklist** section listing every
  `[TODO: ...]` and `[NOT FOUND ...]` marker you generated, so the RE/SA can
  address them in Phase 1.

### CONSTRAINTS (non-negotiable per SOP v2.0)

1. Every factual claim (class name, route, method) must cite the source file path.
2. If a file has not been opened and read, the claim must be marked `[TODO: verify]`.
3. Do not fabricate method names, business logic descriptions, or configuration values.
4. Nullable context and IsTestProject values must be reported as-is from the project specs.
5. Cross-solution dependencies shown as `[style=dotted]` in the graph are NuGet packages,
   not project references — treat them accordingly.
```


