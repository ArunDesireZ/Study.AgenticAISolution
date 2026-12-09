# AIEnabledRE agents

Each child directory is a separate, runnable Python Copilot SDK agent for one
existing analysis tool:

- `solution-inventory-agent/` — solution/project metadata inventory
- `project-dependency-graph-agent/` — project dependency graph generation
- `call-graph-analyzer-agent/` — C# method call-graph analysis

Each folder contains its own `agent.py`, `tool_calls.py`, `agents.md`, context,
requirements, README, and offline tests. Setup and run instructions are in each
agent's README.
