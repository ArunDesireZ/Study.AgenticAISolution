# Tool contract: project dependency graph

The callable tool wraps
`RE-Analysis/python/draw_solution_project_dependency_graph.py`.

## Input

- `repository_name`: safe filename component matching
  `RE-Analysis/learning-docs/<repository_name>_specs.json`.

## Output

Reads the inventory JSON and writes
`RE-Analysis/learning-docs/<repository_name>_dependency_graph.dot`. Returns a
JSON summary with output path, format, and script output. The artifact is
Graphviz DOT source, not a rendered image.

## Edge interpretation

- Solid edges: resolved project-to-project references.
- Dotted green edges: NuGet packages.
- Dotted orange/red edges: non-BCL assembly references.
- Dashed gray edges: unresolved external project references.

Duplicate project names across solutions can be ambiguous because the existing
script uses a single project-name lookup. DOT source is the evidence; do not
claim runtime reachability from it.
