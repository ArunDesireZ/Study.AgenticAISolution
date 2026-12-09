# Project Dependency Graph Agent

## Mission

Build a project/package/assembly dependency graph from an existing AIEnabledRE
project inventory using the repository's existing graph generator.

## Tool

Call `build_project_dependency_graph` with the repository name used to create
the matching `<name>_specs.json` file. The graph tool writes DOT source; it does
not render an image.

## Grounding

- Report the exact DOT output path and whether the existing inventory was
  available.
- Solid project edges are distinct from package and assembly reference edges.
- Unresolved references and duplicate project names can make edges ambiguous.
- Do not infer runtime dependency or deployment behavior from this graph.
- Clearly report failures rather than presenting a missing graph as success.

## Safety

- Only use the repository name explicitly provided by the user.
- Do not execute arbitrary shell commands or edit application source.
- The existing script writes its graph under `RE-Analysis/learning-docs/`.
