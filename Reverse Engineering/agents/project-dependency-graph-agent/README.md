# Project Dependency Graph Agent

An independent Python Copilot SDK agent that runs the existing AIEnabledRE
dependency-graph generator against a previously generated specs JSON.

## Requirements and setup

- Python 3.11+
- Authenticated GitHub Copilot CLI/SDK
- AIEnabledRE checkout (or set `AIENABLEDRE_ROOT`)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r agents/project-dependency-graph-agent/requirements.txt
python -m copilot download-runtime
```

The existing Python script imports the Graphviz Python package. The Graphviz
system executable is not needed because the script writes DOT source, not an
image.

## Run

```bash
python agents/project-dependency-graph-agent/agent.py \
  "Build the dependency graph for repository inventory named ecomm-nc-oms"
```

Pass `--model MODEL` or set `COPILOT_MODEL` to choose a model. The specs file
must already exist at `RE-Analysis/learning-docs/<name>_specs.json`.

## Direct tool function

`tool_calls.build_project_dependency_graph(repository_name)` invokes
`RE-Analysis/python/draw_solution_project_dependency_graph.py`, validates the
DOT result, and returns its path and format.
