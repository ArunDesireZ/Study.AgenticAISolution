# Solution Inventory Agent

An independent Python Copilot SDK agent for invoking AIEnabledRE's existing
solution/project inventory generator.

## Requirements and setup

- Python 3.11+
- Authenticated GitHub Copilot CLI/SDK
- AIEnabledRE checkout (or set `AIENABLEDRE_ROOT`)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r agents/solution-inventory-agent/requirements.txt
python -m copilot download-runtime
```

## Run

```bash
python agents/solution-inventory-agent/agent.py \
  "Inventory projects under /path/to/source"
```

Pass `--model MODEL` or set `COPILOT_MODEL` to choose a model. The tool
generates `RE-Analysis/learning-docs/<source-basename>_specs.json`.

## Direct tool function

`tool_calls.inventory_solution_projects(source_directory)` invokes the existing
`RE-Analysis/python/generate_solution_project_specs.py` script and returns a
JSON summary. It runs with an argument array, validates its output, and reports
individual project metadata parse errors.
