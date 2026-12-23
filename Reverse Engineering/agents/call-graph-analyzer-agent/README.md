# Call Graph Analyzer Agent

An independent Python Copilot SDK agent that invokes the existing Roslyn-based
CallGraphAnalyzer for a C# solution or project.

## Requirements and setup

- Python 3.11+
- Authenticated GitHub Copilot CLI/SDK
- AIEnabledRE checkout (or set `AIENABLEDRE_ROOT`)
- .NET SDK 10

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r agents/call-graph-analyzer-agent/requirements.txt
python -m copilot download-runtime
```

## Run

```bash
python agents/call-graph-analyzer-agent/agent.py \
  "Analyze the call graph for /path/to/App.sln"
```

Use `--model MODEL` or `COPILOT_MODEL` to select a Copilot model. The default
JSON output is written to
`RE-Analysis/learning-docs/call-graphs/<solution-name>.callgraph.json`. A
custom JSON output path can be supplied by the callable tool; relative paths
resolve from AIEnabledRE root.

## Direct tool function

`tool_calls.analyze_solution_call_graph(solution_path, output_path="")`
invokes `dotnet run --project CallGraphAnalyzer/CallGraphAnalyzer.csproj`,
validates the JSON summary, and returns output location and summary counts.
Static edges do not establish runtime execution.
