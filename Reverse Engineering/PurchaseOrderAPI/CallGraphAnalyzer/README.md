# CallGraphAnalyzer
 
CallGraphAnalyzer is a .NET console tool that builds a C# call graph from a solution or project using Roslyn (`MSBuildWorkspace`).
 
It extracts:
- Methods and constructors discovered in source
- Internal call edges (source-to-source method calls)
- External call sites (calls resolved to metadata/framework/nuget symbols)
- Summary counts (projects, methods, internal edges, external calls)
 
## Requirements
 
- .NET SDK 10.0 (project target: `net10.0`)
- A buildable C# `.sln` or `.csproj`
 
## Build
 
From the repository root:
 
```bash
dotnet build CallGraphAnalyzer/CallGraphAnalyzer.csproj
```
 
Or from this folder:
 
```bash
dotnet build
```
 
## Usage
 
```text
CallGraphAnalyzer <path-to-.sln-or-.csproj-or-.json> [output.json|output-directory]
```
 
## Common commands
 
From repository root (`Costco`):
 
```bash
# Build analyzer
dotnet build CallGraphAnalyzer/CallGraphAnalyzer.csproj
 
# Run against Costco.sln (auto output path)
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- Costco.sln
 
# Run against Costco.sln with explicit output file
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- Costco.sln RE-Analysis/learning-docs/call-graphs/Costco.callgraph.json
 
# Run batch mode with existing specs and explicit output directory
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- RE-Analysis/learning-docs/ecomm-nc-oms_specs.json RE-Analysis/learning-docs/call-graphs
 
# Run batch mode for webapi specs
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- RE-Analysis/learning-docs/ecomm-webapi_specs.json RE-Analysis/learning-docs/call-graphs
```
 
PowerShell equivalents from repository root:
 
```powershell
dotnet build .\CallGraphAnalyzer\CallGraphAnalyzer.csproj
dotnet run --project .\CallGraphAnalyzer\CallGraphAnalyzer.csproj -- .\Costco.sln
dotnet run --project .\CallGraphAnalyzer\CallGraphAnalyzer.csproj -- .\RE-Analysis\learning-docs\ecomm-nc-oms_specs.json .\RE-Analysis\learning-docs\call-graphs
```
 
### 1) Analyze a single solution
 
```bash
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- path/to/MySolution.sln
```
 
### 2) Analyze a single project with explicit output file
 
```bash
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- path/to/MyProject.csproj path/to/output.json
```
 
### 3) Batch mode from JSON specs
 
If input ends with `.json`, the tool expects a JSON array with `sln_path` entries:
 
```json
[
  { "sln_path": "../ws/ecomm-nc-oms/Source/MySolution.sln" },
  { "sln_path": "../ws/ecomm-webapi/Source/WebApi.sln" }
]
```
 
Run batch mode:
 
```bash
dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj -- path/to/specs.json path/to/output-dir
```
 
In batch mode, the second argument is treated as an output directory. One file is produced per solution:
- `<SolutionName>.callgraph.json`
 
## Output location rules
 
When output is not provided, default output is:
- `<InputName>.callgraph.json`
 
Directory selection logic:
- If an ancestor directory contains `RE-Analysis`, output goes to `RE-Analysis/learning-docs/call-graphs`
- Otherwise output goes to the current working directory
 
## Output shape
 
Top-level JSON fields:
- `summary`
- `methods`
- `external_calls`
 
Example (abbreviated):
 
```json
{
  "summary": {
    "projects": 12,
    "methods": 345,
    "internal_edges": 1021,
    "external_calls": 764
  },
  "methods": {
    "global::MyNamespace.MyType.MyMethod(int)": {
      "key": "global::MyNamespace.MyType.MyMethod(int)",
      "signature": "public void MyNamespace.MyType.MyMethod(int value)",
      "returnType": "void",
      "file": "C:/repo/src/MyType.cs",
      "line": 42,
      "calls": [
        "global::MyNamespace.MyType.Helper()"
      ],
      "externalCalls": [
        {
          "callee": "global::System.Console.WriteLine(string?)",
          "signature": "public static void System.Console.WriteLine(string? value)",
          "line": 45
        }
      ]
    }
  },
  "external_calls": [
    {
      "caller": "global::MyNamespace.MyType.MyMethod(int)",
      "callerSignature": "public void MyNamespace.MyType.MyMethod(int value)",
      "callee": "global::System.Console.WriteLine(string?)",
      "calleeSignature": "public static void System.Console.WriteLine(string? value)",
      "file": "C:/repo/src/MyType.cs",
      "line": 45
    }
  ]
}
```
 
## Exit codes
 
- `0`: success
- `1`: invalid usage or no `sln_path` entries in batch JSON
- `2`: batch mode completed with one or more failed solutions
 
## Notes
 
- Paths in batch JSON are resolved relative to the JSON file location.
- Duplicate `sln_path` entries are de-duplicated (case-insensitive).
- Solutions that cannot be found in batch mode are skipped with a warning.
- Roslyn workspace warnings are printed as `[WARN]` messages.