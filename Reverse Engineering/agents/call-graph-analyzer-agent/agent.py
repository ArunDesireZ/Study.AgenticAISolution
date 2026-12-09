"""Copilot SDK agent for AIEnabledRE C# call-graph analysis."""

from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path

from copilot import CopilotClient, define_tool
from copilot.session_events import AssistantMessageData
from pydantic import BaseModel, Field

from tool_calls import ToolExecutionError, analyze_solution_call_graph, find_project_root


AGENT_DIR = Path(__file__).resolve().parent


class CallGraphParams(BaseModel):
    solution_path: str = Field(description="Existing .sln or .csproj file to analyze.")
    output_path: str = Field(
        default="",
        description="Optional JSON output path; relative paths resolve from AIEnabledRE root.",
    )


@define_tool(description="Analyze C# method calls in a .sln or .csproj using Roslyn.")
def analyze_solution_call_graph_tool(params: CallGraphParams) -> str:
    return analyze_solution_call_graph(params.solution_path, params.output_path)


async def run_agent(request: str, model: str) -> str:
    root = find_project_root()
    try:
        instructions = (AGENT_DIR / "agents.md").read_text(encoding="utf-8")
        contract = (AGENT_DIR / "context" / "tool-contract.md").read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolExecutionError(f"Could not load agent instructions/context: {exc}") from exc

    prompt = (
        f"{instructions}\n\n{contract}\n\n"
        "Use the registered call graph tool for the user's request. "
        "Report output path and counts, ground claims in signatures and source "
        "locations, and disclose analysis limitations. Do not equate static "
        "edges with runtime execution.\n\n"
        f"## User request\n{request}"
    )
    async with CopilotClient(working_directory=str(root)) as client:
        async with await client.create_session(
            model=model, tools=[analyze_solution_call_graph_tool]
        ) as session:
            response = await session.send_and_wait(prompt)

    if response is None or not isinstance(response.data, AssistantMessageData):
        raise ToolExecutionError("Copilot session returned no assistant message.")
    return response.data.content


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="Which C# solution or project should be analyzed?")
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
