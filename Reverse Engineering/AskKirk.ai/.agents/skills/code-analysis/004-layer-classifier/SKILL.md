---
name: 004-layer-classifier
description: 'Step 4 of the Code Analysis pipeline. Classifies each project into a Clean Architecture layer (Api, Application, Domain, Infrastructure, Tests). Use when building the layered architecture diagram for the architecture document.'
user-invocable: false
---

# Layer Classifier

## When to Use
After [001-repo-scanner](../001-repo-scanner/SKILL.md), to group projects for the layered architecture diagram.

## Classification Rules
- Test project: `<IsTestProject>true</IsTestProject>` in the `.csproj`, or a reference to `xunit`, `NUnit` or `MSTest.TestFramework` → **Tests** (checked first).
- Project name ends with `.Api` → **Api**
- Project name ends with `.Application` → **Application**
- Project name ends with `.Domain` → **Domain**
- Project name ends with `.Infrastructure` → **Infrastructure**
- The project folder name does not matter (the Api folder may lack the `.Api` suffix); classify by project name, not path.
- Otherwise, infer by contents: has controllers (`[ApiController]`/`ControllerBase`) → Api; uses `DbConnection`/Dapper/EF Core `DbContext` → Infrastructure.

## Output
`{ Api: [...], Application: [...], Domain: [...], Infrastructure: [...], Tests: [...] }` plus an ASCII layered diagram (`Api -> Application -> Domain <- Infrastructure`) for the `{{LAYERED_ARCHITECTURE_DIAGRAM}}` placeholder.
