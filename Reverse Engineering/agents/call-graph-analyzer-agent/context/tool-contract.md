# Tool contract: C# call graph

The callable tool wraps
`dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- <input>
[output]`.

## Input

- `solution_path`: existing `.sln` or `.csproj` file.
- `output_path`: optional JSON path. Relative paths resolve from AIEnabledRE
  root. When omitted, output is
  `RE-Analysis/learning-docs/call-graphs/<input-name>.callgraph.json`.

## Output

The CallGraphAnalyzer JSON contains `summary`, `methods`, and `external_calls`.
Summary counts include projects, methods, internal edges, and external calls.
Method records include method key/signature, return type, file and line,
internal calls, and external calls.

## Prerequisites and limits

- Requires .NET SDK 10 as specified by `CallGraphAnalyzer.csproj`.
- Requires the target solution/project to load through Roslyn/MSBuild.
- Workspace warnings and unavailable project dependencies may reduce coverage.
- Static call edges are not proof of runtime execution.
