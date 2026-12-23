---
name: 002-dependency-analyzer
description: 'Step 2 of the Code Analysis pipeline. Builds project-to-project and project-to-NuGet dependency graphs for the solution. Use after 001-repo-scanner to detect layering violations and produce a Mermaid dependency diagram for the architecture document.'
user-invocable: false
---

# Dependency Analyzer

## When to Use
After [001-repo-scanner](../001-repo-scanner/SKILL.md) has produced the project inventory.

## Procedure
1. For each project, list `ProjectReference` targets as internal edges.
2. Group `PackageReference`s with versions. Flag a package as a platform (in-house) package when its ID starts with `{{CompanyPrefix}}.`, where `{{CompanyPrefix}}` is the first dot-separated segment of the longest common prefix of the project names in the inventory. If the project names share no common prefix, flag none.
3. Emit a Mermaid `graph TD` (or `graph LR`) diagram of internal edges.
4. Detect cycles and layering violations (e.g., Domain referencing Infrastructure).

## Output
A Mermaid dependency graph and a list of external package references, grouped by project, for the `{{DEPENDENCY_GRAPH}}` section of the architecture doc.
