Generate grounded architecture.md documents for OMS .NET solutions. Runs the existing generate_architecture_prompts.py script unchanged to produce per-solution prompt files, then executes each prompt against the real source code and writes the result using the architecture output template. Use whenever the user asks for architecture docs, Day-Zero inventory, Phase 0 codebase inventory, solution architecture, component breakdown, Mermaid architecture diagrams, DI registration docs, or mentions generating prompts or docs for one or more OMS solutions, even if they don't say "architecture.md".

Generate Architecture (NationalBuying-Svc-PurchaseOrder)

Produces docs/architecture/NationalBuying-Svc-PurchaseOrder.architecture.md, grounded strictly in code that was actually read.

Files involved
Role	Path (relative to repo root)	Editable?
Script	python/generate_architecture_prompts.py	NO. Never modify.
Prompt template (script input)	.agents/skills/generate-architecture-agent/references/template.md	No
Specs (script input)	docs/dependency-graphs/PurchaseOrderAPI_specs.json	See Step 1
Dependency graph (script input)	docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot	No
DB schema (script input)	docs/NationalApp_Dev_Master_DB-Database-Document.md	No
Script's own output	docs/architecture-prompt/<SolutionName>.prompt.md	Script output only
Prompt, final location	docs/architecture-prompt/NationalBuying-Svc-PurchaseOrder.prompt.md	Same as script output — no copy step needed
Output template	.agents/skills/generate-architecture-agent/references/template.md	No
Final document	docs/architecture/NationalBuying-Svc-PurchaseOrder.architecture.md	Agent writes
Where <ROOT_DIR> is

The script sets ROOT_DIR to one folder above its own folder. Because the script is at python/generate_architecture_prompts.py, ROOT_DIR is the repo root (this workspace folder). All inputs and outputs now resolve under the repo root: docs/dependency-graphs/, docs/NationalApp_Dev_Master_DB-Database-Document.md, .agents/skills/generate-architecture-agent/references/template.md, and docs/architecture-prompt/. There is no dependency on any RE-Analysis/ folder anymore.

The agent must therefore:

Confirm the files listed above exist at those repo-root-relative paths before running the script.
If any is missing, stop and ask the user. Do not edit the script. Report exactly which file is missing and its expected path.
Solution map (from NationalBuying-Svc-PurchaseOrder.sln)
Project	csproj path
Costco.NationalApp.PurchaseOrder.Api	src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj
Costco.NationalApp.PurchaseOrder.Application	src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj
Costco.NationalApp.PurchaseOrder.Domain	src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj
Costco.NationalApp.PurchaseOrder.Infrastructure	src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj
UnitTests	UnitTests/UnitTests.csproj
(solution folder) Solution Items	nuget.config

Watch for: the Api project lives in a folder without the .Api suffix. Solution Items is a solution folder, not a project.

Step 1: Preflight

Confirm every file above exists (script, the four script inputs, the output template), plus the .sln and the src/ and UnitTests/ folders. Create docs/architecture/ and docs/architecture-prompt/ if missing. Stop and name any missing input.

The script reads solutions only from the specs JSON, so it must contain a NationalBuying-Svc-PurchaseOrder entry. Search for it. If it is missing, do not change the script. Tell the user to add the entry (or regenerate the specs JSON) and offer this seed, which holds only what the .sln proves:

json
{
  "solution": "NationalBuying-Svc-PurchaseOrder",
  "sln_path": "NationalBuying-Svc-PurchaseOrder.sln",
  "projects": [
    { "project": "Costco.NationalApp.PurchaseOrder.Api", "projectid": "<match the .dot node name>",
      "csproj_path": "src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj",
      "project-specs": { "SDK": "", "TargetFramework": "", "ProjectRefs": [], "Packages": [] } },
    { "project": "Costco.NationalApp.PurchaseOrder.Application", "projectid": "<...>",
      "csproj_path": "src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj",
      "project-specs": { "SDK": "", "TargetFramework": "", "ProjectRefs": [], "Packages": [] } },
    { "project": "Costco.NationalApp.PurchaseOrder.Domain", "projectid": "<...>",
      "csproj_path": "src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj",
      "project-specs": { "SDK": "", "TargetFramework": "", "ProjectRefs": [], "Packages": [] } },
    { "project": "Costco.NationalApp.PurchaseOrder.Infrastructure", "projectid": "<...>",
      "csproj_path": "src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj",
      "project-specs": { "SDK": "", "TargetFramework": "", "ProjectRefs": [], "Packages": [] } },
    { "project": "UnitTests", "projectid": "<...>", "csproj_path": "UnitTests/UnitTests.csproj",
      "project-specs": { "SDK": "", "TargetFramework": "", "ProjectRefs": [], "Packages": [] } }
  ]
}

SDK, TargetFramework, ProjectRefs and Packages are blank on purpose: they come from the csproj files, not the .sln. Never fill them from memory.

The script expects the template to be named Architecture_Generation_template.prompt.md. If the file on disk is named differently, ask the user to rename it.

Step 2: Generate the prompt

From the python/ folder, with no arguments and no changes:

bash
python generate_architecture_prompts.py

Expected: one [NN] ...prompt.md line per solution and a final Done — N prompt file(s) written. If the script fails, report the full error and stop.

Then copy the NationalBuying prompt (a _2 suffix means a duplicate entry; see Section 8 of the template) from the script's output folder into docs/architecture-prompt/:

bash
cp "<ROOT_DIR>/RE-Analysis/prompts/architecture/NationalBuying-Svc-PurchaseOrder.prompt.md" docs/architecture-prompt/

Do not copy the other solutions' prompts. The {{Nullable}} placeholder stays in the prompt on purpose; resolve it per project from the csproj.

Output path override

The generated prompt tells you to save to RE-Analysis/learning-docs/architecture/NationalBuying-Svc-PurchaseOrder/. Ignore that. The user's required locations are docs/architecture/ for the document and docs/architecture-prompt/ for the prompt. Do not edit the prompt to hide the mismatch; note the override once in the run summary.

Step 3: Read the code, then write

Follow docs/architecture-prompt/NationalBuying-Svc-PurchaseOrder.prompt.md section by section. Read the files first, in this order:

The five csproj files: SDK, TargetFramework, Nullable, ProjectReference, PackageReference.
nuget.config: only to list package sources (Section 8).
Api project: Program.cs / Startup.cs, controllers, middleware, appsettings*.json.
Application: handlers, services, interfaces, and any Add...(this IServiceCollection ...) extensions.
Domain: entities, value objects, interfaces.
Infrastructure: repositories, clients, publishers/consumers, DI extensions.
UnitTests: framework, and what each test folder covers.
Style decision tree (verify each answer from files)
MediatR in Application? → Mediator / CQRS. List IRequest / IRequestHandler files.
A separate Query project? → None in the .sln, so a CQRS read/write split is not indicated by layout.
Api + Application + Domain + Infrastructure? → Layered / Clean-style layout. This project set uses Domain, so confirm layer responsibilities from csproj references and code. Do not assume the dependency direction.
MethodBoundaryAspect.Fody? → AOP; add the Section 7 note.
Otherwise check communication packages: Pub/Sub, Event Hubs, MSMQ, SqlClient, WCF.
Rules
Every factual claim cites a relative file path (plus class or method when possible).
Dotted graph edges are NuGet packages. Section 3 uses only project-to-project references.
Mermaid contains verified components only; mark the rest %% [TODO: verify this component].
The DB schema file is OMS-wide. Cite a table or stored procedure only if code in this solution uses it.
Never use "likely", "typically" or "probably" in place of evidence.
BizTalk handling applies only if a .btproj or Microsoft.BizTalk.* reference actually appears; if so, report it as a finding.
Step 4: Write the document

Use .agents/skills/generate-architecture-agent/references/template.md exactly: metadata header, Sections 1–8, Verification Checklist. Keep every header, even when empty. Save to:

docs/architecture/NationalBuying-Svc-PurchaseOrder.architecture.md

Step 5: Self-check
 Header table complete (reviewer left as TODO)
 Sections 1–8 and the Verification Checklist present
 A Section 2 subsection for each of the five projects, and none for Solution Items
 Api csproj path uses the folder without the .Api suffix
 Every Mermaid node maps to a real project or class, or is marked TODO
 Every factual sentence has a path citation
 The checklist count matches the markers in the body
 The prompt is in docs/architecture-prompt/ and the document in docs/architecture/
 The script, template and inputs are unchanged
Step 6: Report

Post: ✔ NationalBuying-Svc-PurchaseOrder — 5 projects read, M TODOs, saved to docs/architecture/... (or ⚠️ BLOCKED — <reason>), mention the output-path override, then list what the RE/SA reviewer should check first.

Common failure modes
Declaring "Clean Architecture" because the project names look familiar.
Documenting Solution Items as a component.
Using the wrong Api folder path.
Fabricating SDK, TargetFramework or package values for the specs JSON.
Editing the Python script to "fix" a path, add this solution, or change where it writes.