Generate grounded per-project README.md documents for the NationalBuying-Svc-PurchaseOrder solution. Runs the existing generate_readme_prompts.py script unchanged to produce a per-solution prompt file, then executes that prompt against the real source code and writes one README.md per project using the README generation template. Use whenever the user asks for module READMEs, per-project README generation, Day-Zero module documentation, entry points/build instructions docs, or mentions generating prompts or docs for project README files, even if they don't say "README.md".

Generate README (NationalBuying-Svc-PurchaseOrder)

Produces one `<ProjectId>.README.md` per project under `docs/readme/NationalBuying-Svc-PurchaseOrder/`, grounded strictly in code that was actually read.

Files involved
| Role | Path (relative to repo root) | Editable? |
|---|---|---|
| Script | python/generate_readme_prompts.py | NO. Never modify. |
| Prompt template (script input) | docs/README_Generation_template.prompt.md | No |
| Specs (script input) | docs/dependency-graphs/PurchaseOrderAPI_specs.json | See Step 1 |
| Dependency graph (script input) | docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot | No |
| DB schema (script input) | docs/NationalApp_Dev_Master_DB-Database-Document.md | No |
| Script's own output | docs/readme-prompt/<SolutionName>.prompt.md | Script output only |
| Final documents | docs/readme/NationalBuying-Svc-PurchaseOrder/<ProjectId>.README.md | Agent writes |

Where ROOT_DIR is

The script sets `ROOT_DIR` to one folder above its own folder. Because the script is at `python/generate_readme_prompts.py`, `ROOT_DIR` is the repo root (this workspace folder). All inputs and outputs resolve under the repo root: `docs/dependency-graphs/`, `docs/NationalApp_Dev_Master_DB-Database-Document.md`, `docs/README_Generation_template.prompt.md`, and `docs/readme-prompt/`. There is no dependency on any `RE-Analysis/` folder.

The agent must therefore:
1. Confirm the files listed above exist at those repo-root-relative paths before running the script.
2. If any is missing, stop and ask the user. Do not edit the script. Report exactly which file is missing and its expected path.

Solution map (from NationalBuying-Svc-PurchaseOrder.sln)
| Project | csproj path |
|---|---|
| UnitTests | UnitTests/UnitTests.csproj |
| Costco.NationalApp.PurchaseOrder.Api | src/Costco.NationalApp.PurchaseOrder/Costco.NationalApp.PurchaseOrder.Api.csproj |
| Costco.NationalApp.PurchaseOrder.Application | src/Costco.NationalApp.PurchaseOrder.Application/Costco.NationalApp.PurchaseOrder.Application.csproj |
| Costco.NationalApp.PurchaseOrder.Domain | src/Costco.NationalApp.PurchaseOrder.Domain/Costco.NationalApp.PurchaseOrder.Domain.csproj |
| Costco.NationalApp.PurchaseOrder.Infrastructure | src/Costco.NationalApp.PurchaseOrder.Infrastructure/Costco.NationalApp.PurchaseOrder.Infrastructure.csproj |
| (solution folder) Solution Items | nuget.config |

Watch for: the Api project lives in a folder without the `.Api` suffix. `Solution Items` is a solution folder, not a project — never generate a README for it. `UnitTests` is a test project (`IsTestProject = true`); its README covers test scope, not entry points.

Step 1: Preflight

Confirm every file above exists (script, the four script inputs, the output template), plus the `.sln`, `src/`, and `UnitTests/` folders. Create `docs/readme-prompt/` and `docs/readme/NationalBuying-Svc-PurchaseOrder/` if missing. Stop and name any missing input.

The script reads solutions only from the specs JSON, so it must contain a `NationalBuying-Svc-PurchaseOrder` entry. If it is missing, do not change the script. Tell the user to add the entry (or regenerate the specs JSON via `project-specs-agent`) instead of fabricating one.

Step 2: Generate the prompt

From the repo root, with no arguments and no changes:
```powershell
python .\python\generate_readme_prompts.py
```
Expected: one `[NN] ...prompt.md` line per solution and a final `Done — N prompt file(s) written`. If the script fails, report the full error and stop.

Output is written directly to `docs/readme-prompt/NationalBuying-Svc-PurchaseOrder.prompt.md` — no copy step is needed (unlike the architecture agent, this script already writes to the final prompt folder).

Output path override

The prompt template tells you to save each README to `RE_Analysis/learning-docs/readme/<solution-name>`. Ignore that. The user's required location is `docs/readme/NationalBuying-Svc-PurchaseOrder/`. Do not edit the prompt or the template to hide the mismatch; mention the override once in the run summary.

Step 3: Read the code, then write

Follow `docs/readme-prompt/NationalBuying-Svc-PurchaseOrder.prompt.md` section by section, for **each project** in its table. Read the files first, in this order:
1. The project's `.csproj`: `SDK`, `TargetFramework`, `Nullable`, `IsTestProject`, `ProjectReference`, `PackageReference`.
2. `Program.cs` / `Startup.cs` and controllers (`*Controller.cs`) for the Api project.
3. Handlers, services, and `Add...(this IServiceCollection ...)` DI extensions for the Application project.
4. Entities, value objects, and interfaces for the Domain project.
5. Repositories, clients, and DI extensions for the Infrastructure project.
6. Test folders and the testing framework (xUnit, Moq, AutoFixture) for UnitTests.

For each project produce the six sections exactly as defined in the prompt template (Module Purpose, Entry Points, Build and Run Instructions, Internal Project Dependencies, External NuGet Package Dependencies, Data Access Pattern). Use the project's own row from the prompt's project table for the `csproj path`, `SDK`, `TargetFramework`, `ProjectRefs`, and `Packages` values — do not re-derive them from memory.

Rules
- Every factual claim cites a relative file path (plus class or method when possible).
- If a claim can't be verified by reading a file, write `[TODO:VERIFY:{path}:{what to check}]` instead of guessing.
- Dotted graph edges (`style=dotted`) are NuGet packages, not project references.
- The DB schema file is OMS-wide; cite a table only if code in this project references it.
- Never use "likely", "typically", or "probably" in place of evidence.
- Omit the "Run" section for non-Api projects (`SDK` ≠ `Microsoft.NET.Sdk.Web`) and the "Run Tests" section unless `IsTestProject` is `true`.

Step 4: Write the documents

For each project, create `docs/readme/NationalBuying-Svc-PurchaseOrder/<ProjectId>.README.md` with the six sections in order. After all project READMEs are written, append (in a single `docs/readme/NationalBuying-Svc-PurchaseOrder/Verification-Checklist.md`) every `[TODO:VERIFY:...]` / `[NOT FOUND ...]` marker generated, grouped by project.

Step 5: Self-check
- [ ] One README per project in the solution map, none for `Solution Items`
- [ ] Api csproj path uses the folder without the `.Api` suffix
- [ ] Every factual sentence has a path citation
- [ ] "Run" section present only for the Api project; "Run Tests" present only for UnitTests
- [ ] The checklist file's marker count matches the markers in the bodies
- [ ] The prompt is in `docs/readme-prompt/` and the documents are in `docs/readme/NationalBuying-Svc-PurchaseOrder/`
- [ ] The script, template, and inputs are unchanged

Step 6: Report

Post: `✔ NationalBuying-Svc-PurchaseOrder — 5 READMEs written, M TODOs, saved to docs/readme/NationalBuying-Svc-PurchaseOrder/` (or `⚠️ BLOCKED — <reason>`), mention the output-path override, then list what the reviewer should check first.

Common failure modes
- Generating a README for `Solution Items`.
- Using the wrong Api folder path (missing the `.Api` suffix removal).
- Including a "Run" section for a non-Api project.
- Fabricating package or framework values instead of citing the prompt's project table.
- Editing the Python script to "fix" a path or change where it writes.
