# Output, Rules, and Known Limitations

## Output
`agents.dependencyGraph.output` — Graphviz DOT source (`rankdir=LR`).
No PNG is rendered; the script only writes DOT text.

### Graph conventions (as emitted by the script)
| Element | Rendering |
|---|---|
| Solution | `cluster_{solution}` subgraph, rounded, light grey |
| Project | box node, filled `lightyellow`, id = `projectid`, label = project name |
| Project to project (resolved) | solid `steelblue` edge |
| Project reference not found in specs | dashed grey box node `extproj_{name}` + dashed grey edge |
| NuGet package | `pkg_{name}` green filled `component` node + dotted green edge |
| Assembly reference | `asm_{name}` `lightsalmon` ellipse + dotted `orangered` edge |

- Common BCL assemblies (`System`, `System.Data`, `System.Xml`, `System.Core`, `System.Web`, `System.Windows.Forms`,
  `System.Drawing`, `System.ServiceModel`, `System.Runtime.Serialization`, `System.Configuration`,
  `System.Data.DataSetExtensions`, `System.Net.Http`, `mscorlib`, `Microsoft.CSharp`, `PresentationCore`,
  `WindowsBase`) are skipped.
- Project references are matched case-insensitively by bare name or with `.csproj`/`.btproj`/`.proj`.
  If the same project name exists in several solutions, the last one read wins.
- Output name uses `{repo_name}` (default `{{SourceName}}`, the workspace root folder name), matching the specs file.

## Rules
- Never hand-edit the generated `.dot`; always regenerate by re-running the script.
- Do not modify `draw_solution_project_dependency_graph.py` to change output; the agent must produce exactly what the script produces.
- Pass the repo name only (not a path); the script resolves input/output as configured in `agents.dependencyGraph`.
- Re-running overwrites the existing `.dot` for the same repo name.
- If the script raises, report the exact traceback — do not fabricate results.

## Known Limitations
- Missing `{repo_name}_specs.json` raises `FileNotFoundError`; the user must run `project-specs-agent` first.
- `ModuleNotFoundError: graphviz` means the Python package is missing (`pip install graphviz`).
- To render an image from the DOT, the Graphviz native tools are needed (`dot -Tpng ...`); that is outside this script.
