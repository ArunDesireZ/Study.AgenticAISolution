---
name: 001-repo-scanner
description: 'Step 1 of the Code Analysis pipeline. Enumerates the solution, its projects, and source files (resolved from the .sln) to build an inventory for architecture analysis. Use as the first step when scanning a .NET solution to (re)generate the architecture document.'
user-invocable: false
---

# Repo Scanner

## When to Use
First step of the Code Analysis Agent pipeline — run before dependency, API, or layer analysis.

## Procedure
0. Context check: run `python <common.context.script> code-analysis check`. If it prints `STATUS: UNCHANGED`, stop the whole pipeline and reuse `{{ArchitectureOutput}}` (see "Context Memory" in the code analysis agent file, `agents.codeAnalysis.agent.file`).
1. Resolve `{{SolutionFile}}` as defined in the Placeholders table of the code analysis agent file (`agents.codeAnalysis.agent.file`).
2. Read every `Project(...)` entry in `{{SolutionFile}}` that points to a `.csproj` and resolve its path relative to the solution folder.
3. Also find any `*.csproj` under `{{WorkspaceRoot}}` outside `bin/` and `obj/` that is not listed in the `.sln` (for example a test project) and mark it `not in solution`.
4. Parse every `.csproj`: extract `TargetFramework`, `Nullable`, `IsTestProject`, `DefineConstants`, `PackageReference`, `ProjectReference`.
5. Walk each project folder for `*.cs` files, excluding `bin/` and `obj/`.
6. Produce an inventory of the solution file plus, per project: name, path, TFM, packages, project references, files, and whether it is in the solution.

## Output
An inventory `{ solutionFile, projects: [{ name, path, tfm, packages, projectRefs, files[] }] }` consumed by `002-dependency-analyzer`, `004-layer-classifier`, and `003-api-surface-extractor` (`agents.codeAnalysis.skills`).
