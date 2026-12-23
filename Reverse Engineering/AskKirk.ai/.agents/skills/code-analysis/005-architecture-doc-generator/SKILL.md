---
name: 005-architecture-doc-generator
description: 'Step 5 (final) of the Code Analysis pipeline. Fills the architecture document template and writes the file `agents.codeAnalysis.output`. Use as the final step after 001-repo-scanner, 002-dependency-analyzer, 003-api-surface-extractor, and 004-layer-classifier have produced their outputs.'
user-invocable: false
---

# Architecture Doc Generator

## When to Use
Final step of the Code Analysis Agent pipeline, once inventory, dependency graph, endpoints, and layers are available.

## Inputs
- Template: [ArchitectureTemplate.md](./assets/ArchitectureTemplate.md)
- Inventory from [001-repo-scanner](../001-repo-scanner/SKILL.md)
- Dependency graph from [002-dependency-analyzer](../002-dependency-analyzer/SKILL.md)
- Endpoint list from [003-api-surface-extractor](../003-api-surface-extractor/SKILL.md)
- Layer map from [004-layer-classifier](../004-layer-classifier/SKILL.md)

## Placeholder Map
| Placeholder | Source |
|---|---|
| `{{SOLUTION_NAME}}` | Inventory solution file, basename without `.sln` |
| `{{GENERATED_ON}}` | Current UTC timestamp (`yyyy-MM-dd HH:mm`) |
| `{{OVERVIEW}}` | 1-2 paragraph summary derived from README + Api project |
| `{{PROJECT_TABLE}}` | Markdown table of projects (Name \| Layer \| TFM \| Purpose) |
| `{{LAYERED_ARCHITECTURE_DIAGRAM}}` | ASCII diagram from `004-layer-classifier` |
| `{{DEPENDENCY_GRAPH}}` | Mermaid graph from `002-dependency-analyzer` |
| `{{API_ENDPOINTS_TABLE}}` | Table of endpoints (Method \| Route \| Auth \| Returns) |
| `{{DOMAIN_MODEL}}` | List of entities/DTOs with fields and file paths |
| `{{CROSS_CUTTING_CONCERNS}}` | Logging/auth/cache/exception/Swagger findings |
| `{{TECH_STACK}}` | TFMs + grouped NuGet packages |
| `{{RISKS_AND_RECOMMENDATIONS}}` | Ranked list of concrete issues found in code |

## Procedure
1. Read [ArchitectureTemplate.md](./assets/ArchitectureTemplate.md).
2. Substitute every placeholder; write `Not determined from source` if unknown.
3. Write the result to `{{ArchitectureOutput}}` (`agents.codeAnalysis.output`). Both placeholders are defined in the code analysis agent file (`agents.codeAnalysis.agent.file`); `{{ApiName}}` is derived from the source, not from the `.sln` file name.
4. Run `python <common.context.script> code-analysis update` to append the change log to the document and rewrite the code-analysis context file.