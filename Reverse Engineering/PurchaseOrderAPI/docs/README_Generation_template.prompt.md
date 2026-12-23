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

**Solution name:** {{SOLUTION_NAME}}
  

**Solution file path:** {{SLN_PATH}}
  
**Database schema file path:** {{DB_SCHEMA_PATH}}

**Projects in this solution:**

{{PROJECT_TABLE}}

**Dependency graph edges for this solution** (extracted from `solution_project_dependency_graph`):

{{DEPENDENCY_GRAPH_EXCERPT}}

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


