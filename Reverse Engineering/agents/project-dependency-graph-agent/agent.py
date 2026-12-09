"""Copilot SDK agent for AIEnabledRE project dependency graphs."""

from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path

from copilot import CopilotClient, define_tool
from copilot.session_events import AssistantMessageData
from pydantic import BaseModel, Field

from tool_calls import ToolExecutionError, build_project_dependency_graph, find_project_root


AGENT_DIR = Path(__file__).resolve().parent


class DependencyGraphParams(BaseModel):
    repository_name: str = Field(
        description="Repository/source-directory basename for an existing *_specs.json inventory."
    )


@define_tool(
    description="Generate a Graphviz DOT project dependency graph from existing inventory JSON."
)
def build_project_dependency_graph_tool(params: DependencyGraphParams) -> str:
    return build_project_dependency_graph(params.repository_name)


async def run_agent(request: str, model: str) -> str:
    root = find_project_root()
    try:
        instructions = (AGENT_DIR / "agents.md").read_text(encoding="utf-8")
        contract = (AGENT_DIR / "context" / "tool-contract.md").read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolExecutionError(f"Could not load agent instructions/context: {exc}") from exc

    prompt = (
        f"{instructions}\n\n{contract}\n\n"
        "Use the registered dependency graph tool to answer the user's request. "
        "State the DOT output path and distinguish project, package, and assembly "
        "edges. Mention ambiguity and do not infer runtime behavior.\n\n"
        f"## User request\n{request}"
    )
    async with CopilotClient(working_directory=str(root)) as client:
        async with await client.create_session(
            model=model, tools=[build_project_dependency_graph_tool]
        ) as session:
            response = await session.send_and_wait(prompt)

    if response is None or not isinstance(response.data, AssistantMessageData):
        raise ToolExecutionError("Copilot session returned no assistant message.")
    return response.data.content


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="Which inventoried repository should be graphed?")
    parser.add_argument(
        "--model",
        default=os.environ.get("COPILOT_MODEL", "gpt-5"),
        help="Copilot model (default: COPILOT_MODEL or gpt-5).",
    )
    args = parser.parse_args()
    try:
        answer = asyncio.run(run_agent(args.request, args.model))
    except (ToolExecutionError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Agent failed: {exc}\n")
    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
