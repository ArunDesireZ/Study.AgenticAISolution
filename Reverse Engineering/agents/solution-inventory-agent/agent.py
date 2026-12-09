"""Copilot SDK agent for AIEnabledRE solution/project inventory."""

from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path

from copilot import CopilotClient, define_tool
from copilot.session_events import AssistantMessageData
from pydantic import BaseModel, Field

from tool_calls import ToolExecutionError, find_project_root, inventory_solution_projects


AGENT_DIR = Path(__file__).resolve().parent


class InventoryParams(BaseModel):
    source_directory: str = Field(
        description="Existing directory to scan recursively for .sln files."
    )


@define_tool(
    description="Inventory .NET solutions and project metadata under a source directory."
)
def inventory_solution_projects_tool(params: InventoryParams) -> str:
    return inventory_solution_projects(params.source_directory)


async def run_agent(request: str, model: str) -> str:
    root = find_project_root()
    try:
        instructions = (AGENT_DIR / "agents.md").read_text(encoding="utf-8")
        contract = (AGENT_DIR / "context" / "tool-contract.md").read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolExecutionError(f"Could not load agent instructions/context: {exc}") from exc

    prompt = (
        f"{instructions}\n\n{contract}\n\n"
        "Use the registered inventory tool for the user's request. "
        "Report the JSON output path, counts, parse errors, and limitations. "
        "Do not infer runtime behavior from project metadata.\n\n"
        f"## User request\n{request}"
    )
    async with CopilotClient(working_directory=str(root)) as client:
        async with await client.create_session(
            model=model, tools=[inventory_solution_projects_tool]
        ) as session:
            response = await session.send_and_wait(prompt)

    if response is None or not isinstance(response.data, AssistantMessageData):
        raise ToolExecutionError("Copilot session returned no assistant message.")
    return response.data.content


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="What source directory should be inventoried?")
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
