# Agent Guide

This guide summarizes the VS Code agents defined in [`.github/agents/`](.github/agents). Each agent file specifies its own scope, inputs, workflow, output, and boundaries; consult that file before running the agent.

## Run the Sequential Pipeline

Use the [agent-pipeline](.github/agents/agent-pipeline.agent.md) custom agent to run the repository analysis workflow end to end. It runs stages serially, does not ask for approval or missing inputs, and marks unavailable stages as skipped or blocked while continuing with independent work.

The default order is project specs → dependency graph → database documentation → call graph → architecture → README-generation prompt → use cases → validation → scoring. Dependency checks determine whether downstream stages can run. Scoring runs last against the artifacts and Validator reports that are actually available.

The README-generation stage creates a prompt file only; it does not write or overwrite `README.md`. For a narrower task, invoke an individual agent directly.

## Available Agents

| Agent | Purpose | Typical trigger / scope |
| --- | --- | --- |
| [agent-pipeline](.github/agents/agent-pipeline.agent.md) | Orchestrates the analysis agents in dependency order with best-effort continuation when inputs or tools are missing. | Run the repository agent pipeline or generate the analysis artifacts end to end. |
| [CodeAnalysisAgent](.github/agents/CodeAnalysisAgent.agent.md) | Analyzes the .NET solution and produces an evidence-cited architecture document using the code-analysis pipeline. | `analyze-architecture` or a request to generate or refresh the architecture document. |
| [generate-architecture-agent](.github/agents/generate-architecture-agent.agent.md) | Creates and verifies a grounded architecture document for the solution. Its configured generator writes the document directly; it does not generate an intermediate prompt. | `run the architecture agent`, `generate-architecture`, or a request to generate or refresh the architecture document. |
| [database-analysis-agent](.github/agents/database-analysis-agent.agent.md) | Reads custom SQL Server tables, views, functions, and stored procedures and documents their schema and logic. Its declared scope is read-only. | `analyze-database` or a request to generate or refresh the database document. |
| [call-graph-analyzer-agent](.github/agents/call-graph-analyzer-agent.agent.md) | Builds and runs the Roslyn call-graph analyzer and writes its JSON output under `docs/call-graphs/`. | `run-callgraph` or a request to regenerate the call graph. |
| [project-specs-agent](.github/agents/project-specs-agent.agent.md) | Runs the project-specification script to generate solution, project, reference, and package metadata. | `run-project-specs` or a request to refresh the project specs JSON. |
| [dependency-graph-agent](.github/agents/dependency-graph-agent.agent.md) | Converts existing project specs into a Graphviz DOT dependency graph. It does not generate the specs JSON. | `run-dependency-graph` or a request to refresh the project dependency graph. |
| [generate-readme-agent](.github/agents/generate-readme-agent.agent.md) | Generates a README-generation prompt file from the configured solution and existing prompt-generation workflow. It explicitly does not write project `README.md` files. | A request to generate or refresh the README prompt. |
| [usecase-generator-agent](.github/agents/usecase-generator-agent.agent.md) | Traces API endpoints and creates a sequentially numbered use-case folder for each endpoint, including feature, reverse-engineering details, sequence diagrams, and business logic documents. | `generate-usecases` or a request to generate or refresh use cases. |
| [validator-agent](.github/agents/validator-agent.agent.md) | Generates endpoint Golden Set rules and validates use cases or a supplied user story against those rules. | `generate-golden-set` for Phase 1; `validate-user-story` for Phase 2; with no phase specified, runs both in order. |
| [scoring-agent](.github/agents/scoring-agent.agent.md) | Evaluates existing reverse- and forward-engineering artifacts and Validator reports, then writes readiness assessments. It does not generate or edit the artifacts it scores. | Specify an artifact type (`architecture`, `readme`, `database`, `callgraph`, `usecase`, or `all`), optionally with a solution name. |

## Typical Workflow

Use the agents that match the artifacts you need. The instruction files establish prerequisites and output locations; for example, the dependency-graph agent requires a project specs file, the use-case generator requires architecture, database, and call-graph artifacts, and the scoring agent consumes existing artifacts plus Validator reports.

1. Generate or refresh the required inventory and analysis artifacts.
2. Generate endpoint use cases and Golden Set rules when needed.
3. Validate use cases or a user story against the Golden Set.
4. Run scoring after the relevant source artifacts and validation reports are present.

Not every task requires every agent. Follow each agent's instructions when inputs are missing or a command fails; do not treat another agent's output as generated unless that agent has run successfully.

## Agent Boundaries

- Agents have distinct deliverables. In particular, `generate-readme-agent` generates a prompt file, not a README; `project-specs-agent` generates specs, not a dependency graph; and `dependency-graph-agent` consumes those specs.
- The call-graph agent's instructions include a scoring follow-up after a successful graph generation.
- The Validator owns rule and coverage findings; the scoring agent consumes Validator report JSON and does not replace validation.
- Agent-specific configuration and skill references are documented in the linked `.agent.md` files. Treat those files as authoritative for exact commands, configuration keys, prerequisites, and safety rules.