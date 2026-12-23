"""
generate_architecture_prompts.py

Generates one architecture prompt markdown file per solution using:
- .agents/skills/generate-architecture-agent/references/template.md (template source)
- docs/dependency-graphs/PurchaseOrderAPI_specs.json (solution/project specs)
- docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot (graphviz edge source)

Output:
- docs/architecture-prompt/<SolutionName>.prompt.md
"""

from __future__ import annotations

import json
import os
import re
from datetime import date
from typing import Dict, List

ROOT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

TEMPLATE_FILE = os.path.join(ROOT_DIR, '.agents', 'skills', 'generate-architecture-agent', 'references', 'template.md')
INPUT_JSON = os.path.join(ROOT_DIR, 'docs', 'dependency-graphs', 'PurchaseOrderAPI_specs.json')
INPUT_GRAPH = os.path.join(ROOT_DIR, 'docs', 'dependency-graphs', 'PurchaseOrderAPI_dependency_graph.dot')
OUTPUT_DIR = os.path.join(ROOT_DIR, 'docs', 'architecture-prompt')
DB_SCHEMA_PATH = os.path.join(ROOT_DIR, 'docs', 'NationalApp_Dev_Master_DB-Database-Document.md')

# ---------------------------------------------------------------------------
# Graph parsing helpers
# ---------------------------------------------------------------------------

def parse_graph_edges(graph_path: str) -> Dict[str, List[str]]:
    """
    Parse the .gv / Graphviz source file and return a dict mapping
    source_node -> list of raw edge lines that involve that source node.
    We store the full edge text so it can be pasted as-is into the prompt.
    """
    edges: Dict[str, List[str]] = {}
    edge_re = re.compile(r'"([^"]+)"\s*->')

    if not os.path.exists(graph_path):
        print(f"[WARN] Graph file not found: {graph_path}")
        return edges

    with open(graph_path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if "->" not in line:
                continue
            match = edge_re.match(line)
            if not match:
                continue
            src = match.group(1)
            edges.setdefault(src, []).append(line)

    return edges


# ---------------------------------------------------------------------------
# Table building
# ---------------------------------------------------------------------------

def build_project_table(projects: List[dict]) -> str:
    """Build markdown table matching Architecture prompt format."""
    header = (
        "| Project | ProjectId | csproj path | SDK | TargetFramework | ProjectRefs | NuGet Packages |"
    )
    divider = (
        "|---------|-----------|-------------|-----|-----------------|-------------|----------------|"
    )
    rows = [header, divider]

    for proj in projects:
        specs = proj.get("project-specs", {})
        refs = ", ".join(specs.get("ProjectRefs", [])) or "(none)"
        pkgs = ", ".join(specs.get("Packages", [])) or "(none)"
        proj_path = proj.get('csproj_path or btproj_path') or proj.get('csproj_path') or ''
        row = (
            f"| {proj.get('project', '')} "
            f"| {proj.get('projectid', '')} "
            f"| {proj_path} "
            f"| {specs.get('SDK', '')} "
            f"| {specs.get('TargetFramework', '')} "
            f"| {refs} "
            f"| {pkgs} |"
        )
        rows.append(row)

    return "\n".join(rows)


def build_dependency_excerpt(project_ids: List[str], edge_map: Dict[str, List[str]]) -> str:
    """Return only edge lines whose source node is one of this solution's project IDs."""
    lines: List[str] = []
    for pid in project_ids:
        lines.extend(edge_map.get(pid, []))
    return "\n".join(lines) if lines else "(no graph edges found for this solution)"


def derive_docs_output_path(sln_path: str) -> str:
    """
    Derive the output path for architecture.md.
    Expected pattern: <solution>.sln -> docs/architecture/
    """
    # Extract the solution name from the path
    sln_name = os.path.splitext(os.path.basename(sln_path))[0]
    return "docs/architecture/"


def render_prompt(template: str, solution: dict, edge_map: Dict[str, List[str]]) -> str:
    """Fill template placeholders with solution-specific data."""
    solution_name = solution.get("solution", "")
    sln_path = solution.get("sln_path", "")
    projects = solution.get("projects", [])

    project_table = build_project_table(projects)
    project_ids = [p.get("projectid", "") for p in projects if p.get("projectid")]
    dependency_excerpt = build_dependency_excerpt(project_ids, edge_map)
    docs_output_path = derive_docs_output_path(sln_path)
    today = date.today().isoformat()

    filled = template
    filled = filled.replace("{{SOLUTION_NAME}}", solution_name)
    filled = filled.replace("{{SLN_PATH}}", sln_path)
    filled = filled.replace("{{DOCS_OUTPUT_PATH}}", docs_output_path)
    filled = filled.replace("{{PROJECT_TABLE}}", project_table)
    filled = filled.replace("{{DEPENDENCY_GRAPH_EXCERPT}}", dependency_excerpt)
    filled = filled.replace("{{DATE}}", today)
    filled = filled.replace("{{DB_SCHEMA_PATH}}", DB_SCHEMA_PATH)
    
    return filled


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def sanitize_filename(name: str) -> str:
    """Replace special characters with underscores for safe filenames."""
    return re.sub(r'[\\/:*?"<>|]', "_", name)


def main() -> None:
    # Load template
    with open(TEMPLATE_FILE, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    # Load solution specs
    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        solutions = json.load(f)

    # Parse graph edges once
    edge_map = parse_graph_edges(INPUT_GRAPH)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Keep duplicates instead of overwriting (e.g., Costco.Services.Partner, Costco.Utilities)
    name_counts: Dict[str, int] = {}

    written = 0
    for solution in solutions:
        solution_name = solution.get("solution", "UnknownSolution")
        safe_base = sanitize_filename(solution_name)

        name_counts[safe_base] = name_counts.get(safe_base, 0) + 1
        occurrence = name_counts[safe_base]

        suffix = "" if occurrence == 1 else f"_{occurrence}"
        out_name = f"{safe_base}{suffix}.prompt.md"
        out_path = os.path.join(OUTPUT_DIR, out_name)

        filled_prompt = render_prompt(prompt_template, solution, edge_map)

        with open(out_path, "w", encoding="utf-8") as out:
            out.write(filled_prompt)

        written += 1
        print(f"[{written:02d}] {out_path}")

    print(f"\nDone — {written} prompt file(s) written to '{OUTPUT_DIR}'")


if __name__ == "__main__":
    main()
