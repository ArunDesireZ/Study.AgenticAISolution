Generate grounded architecture.md documents for .NET solutions. Runs the script in agents.architecture.script, which reads the solution's csproj, .cs and appsettings files and writes the final architecture.md directly using references/template.md as the structure. No prompt file is generated. The agent then verifies and completes TODO markers through the filesystem MCP server. Use whenever the user asks for architecture docs, Day-Zero inventory, Phase 0 codebase inventory, solution architecture, component breakdown, Mermaid architecture diagrams, DI registration docs, or mentions generating docs for one or more solutions, even if they don't say "architecture.md".

# Generate Architecture (dynamic, any solution)

Produces the file at `agents.architecture.output`, grounded strictly in code that was actually read.

## Configuration (single source of truth)

All paths come from `agents.config.json` at the repo root, key `agents.architecture` (plus `common`). Read it first; if a path written in this skill differs from the config, the config wins. Relevant keys: `agent.file`, `skill.file`, `templates.architecture`, `script`, `scriptWorkingDirectory`, `scriptArgs`, `inputs.specsGlob`, `inputs.dependencyGraphGlob`, `inputs.databaseDocGlob`, `output`, `createDirs`, `chainScoringArtifactType`, and `common.solutionDiscovery`. The Python script reads this same config (including `agents.architecture.settings`) and has no hardcoded paths or solution names. If a required key is missing it stops with a message naming the key; report that to the user.

## Placeholders (resolve in Step 0, never hardcode)

| Placeholder | How to resolve |
|---|---|
| `<SolutionName>` | `--solution` value from the user; otherwise the single `*.sln` file name at the repo root (without extension). If several `.sln` files exist, ask the user which one. |
| `<SlnPath>` | Path of that `.sln`, relative to the repo root. |
| `<SpecsJson>` | The file matching `agents.architecture.inputs.specsGlob` that contains an entry whose `"solution"` equals `<SolutionName>`. |
| `<DotGraph>` | The file matching `agents.architecture.inputs.dependencyGraphGlob`. |
| `<DbDoc>` | The file matching `agents.architecture.inputs.databaseDocGlob`, if any (optional per `databaseDocOptional`). If none exists, skip stored-procedure/table citations. |
| `<Projects>` | Every `Project(...)` line of the `.sln` whose path ends in `.csproj` (name + relative path). Use the path exactly as listed. |
| `<SolutionItems>` | Solution folders in the `.sln` (project type GUID `2150E333-...`). These are not components. |

## Files involved

| Role | Path (relative to repo root) | Editable? |
|---|---|---|
| Script (`agents.architecture.script`) | `agents.architecture.script` value | Only when the user asks. |
| Template (`agents.architecture.templates.architecture`) | `.agents/skills/generate-architecture-agent/references/template.md` | No |
| Specs (`inputs.specsGlob`) | `<SpecsJson>` | See Step 1 |
| Dependency graph (`inputs.dependencyGraphGlob`) | `<DotGraph>` | No |
| DB schema (`inputs.databaseDocGlob`) | `<DbDoc>` | No |
| Final document (`agents.architecture.output`) | the `agents.architecture.output` value | Script writes, agent completes |
| Prompt file | None, not generated | n/a |

The script sets ROOT_DIR to the folder above its own, so all inputs and outputs resolve under the repo root.

## Step 0: Discover

1. List `*.sln` at the repo root; resolve `<SolutionName>` and `<SlnPath>`.
2. Read the `.sln` and build `<Projects>` and `<SolutionItems>`. Do not use any remembered project list.
3. Report the plan: solution name, number of projects, overwrite policy (default skip; `--overwrite` only when the user asks or the doc is being refreshed).

## Step 1: Preflight

Confirm these exist; stop and name any that are missing, without editing the script:
- the script, the template, the `.sln`, `common.paths.sourceRoot` (or the folders the `.sln` paths point to)
- every `.csproj` path from `<Projects>`
- `<SpecsJson>` and `<DotGraph>` (resolve with the config globs `inputs.specsGlob` and `inputs.dependencyGraphGlob`)

Create each folder in `agents.architecture.createDirs` if missing. Do not create the architecture prompt folder (`common.paths.architecturePromptDir`).

The script reads solutions only from the specs JSON. Search it for `"solution": "<SolutionName>"`. If absent, do not change the script; tell the user to add the entry or regenerate the specs JSON (`agents.projectSpecs.script`), and offer a seed built from `<Projects>`:

```json
{
  "solution": "<SolutionName>",
  "sln_path": "<SlnPath>",
  "projects": [
    { "project": "<name from .sln>", "projectid": "<match the .dot node name>",
      "csproj_path": "<path from .sln>",
      "project-specs": { "SDK": "", "TargetFramework": "", "ProjectRefs": [], "Packages": [] } }
  ]
}
```

One object per project in `<Projects>`. SDK, TargetFramework, ProjectRefs and Packages stay blank: they come from the csproj files. Never fill them from memory.

## Step 1b: Context check

Run `python <common.context.script> architecture check` from the repo root. It compares SHA-256 fingerprints of the `.sln`, csproj, `.cs`, appsettings, `nuget.config`, specs JSON, dependency graph, database doc, template, script and the `agents.architecture` config block with the architecture context file.

- `STATUS: UNCHANGED`: stop here. Do not run the script or re-verify; report the existing document and the summary the check printed.
- `CHANGED`, `NO_CONTEXT` or `OUTPUT_MISSING`: continue. The check saves the previous document so Step 5b can compare.

## Step 2: Generate

From `agents.architecture.scriptWorkingDirectory`, using `agents.architecture.script` and `agents.architecture.scriptArgs` (add `--overwrite` only when the user asks or the document is being refreshed):

```
python generate_architecture_prompts.py --solution <SolutionName> --overwrite
```

Omit `--overwrite` to skip an existing document. Expected: one `[OK]` line with the output path. On failure, report the full error and stop.

## Step 2b: Verify through MCP

Use the filesystem MCP tools (read_text_file, read_multiple_files, search_files, directory_tree) to open the files behind each `[TODO]` / `[NOT FOUND]` marker. Replace a marker only with a fact found in a file you opened, and cite the path. Leave everything else as a marker.

## Step 3: Read the code

Read in this order, for every project in `<Projects>`:
1. Each csproj: SDK, TargetFramework, Nullable, ProjectReference, PackageReference, DefineConstants.
2. `nuget.config` (if listed in `<SolutionItems>` or present at root): package sources only.
3. Host project (the one with a Web/Worker SDK or `Program.cs`/`Startup.cs`): controllers, middleware, `appsettings*.json`, `Properties/launchSettings.json`.
4. Remaining projects: services, handlers, interfaces, repositories, clients, publishers/consumers, and any `Add...(this IServiceCollection ...)` extensions.
5. Test projects (`IsTestProject=true` or test-framework packages): framework and what each folder covers.

### Style decision tree (verify each answer from files)
- MediatR package and `IRequest`/`IRequestHandler` types? Mediator / CQRS; list the files.
- A separate Query project in `<Projects>`? If none, a CQRS read/write split is not indicated by layout.
- Layer-named projects (Api/Application/Domain|Core/Infrastructure)? Layered / Clean-style is only a hint; confirm from csproj references and code. Do not assume dependency direction.
- `MethodBoundaryAspect.Fody`? AOP; add the DI-section note.
- Otherwise check communication packages: Pub/Sub, Event Hubs, MSMQ, SqlClient, WCF, HTTP clients.

## Rules
- Every factual claim cites a relative file path (class or method when possible).
- Dotted graph edges are NuGet packages. Section 3 uses only project-to-project references.
- Mermaid contains verified components only; mark the rest `%% [TODO: verify this component]`.
- Cite a DB table or stored procedure only if code in this solution uses it.
- Never use "likely", "typically" or "probably" in place of evidence.
- BizTalk applies only if a `.btproj` or `Microsoft.BizTalk.*` reference appears.
- Solution folders are never documented as components.
- Endpoints, queue names, DI lifetimes and external systems come from code/config, never from assumption.

## Step 4: Write

Follow `references/template.md` exactly: metadata header, Sections 1-8, Verification Checklist. Keep every header, even when empty. Save to `agents.architecture.output`.

## Step 5: Self-check
- [ ] Header table complete (reviewer left as TODO)
- [ ] Sections 1-8 and the Verification Checklist present
- [ ] One Section 2 subsection per project in `<Projects>`, none for `<SolutionItems>`
- [ ] Each csproj path matches the `.sln` exactly
- [ ] Every Mermaid node maps to a real project or class, or is marked TODO
- [ ] Every factual sentence has a path citation
- [ ] Checklist counts match the markers in the body
- [ ] Document is at `agents.architecture.output`; no prompt file exists
- [ ] Script, template and inputs unchanged

## Step 5b: Context update

After Step 2b and Step 5 are finished, run `python <common.context.script> architecture update`. It diffs the previous and new document by section (the `Generated` date line is ignored), appends the result to the end of the architecture document as an `Agent Change Log` section between `CONTEXT-CHANGELOG` markers (older entries kept), and rewrites the architecture context file. Do not edit either by hand, and do not count the change log toward the Verification Checklist.

## Step 6: Report

Post: `✔ <SolutionName> — N projects read, M TODOs, saved to <agents.architecture.output>` (or `⚠️ BLOCKED — <reason>`), then list what the RE/SA reviewer should check first. Then run the scoring agent with artifact type `architecture`, if available.

## Common failure modes
- Declaring "Clean Architecture" because project names look familiar.
- Documenting a solution folder as a component.
- Hardcoding a project list or path instead of reading the `.sln`.
- Fabricating SDK, TargetFramework or package values.
- Editing the Python script to fix a path, add a solution, or change where it writes.
