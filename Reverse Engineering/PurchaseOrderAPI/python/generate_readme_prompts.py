"""
generate_readme_prompts.py

Reads docs/dependency-graphs/PurchaseOrderAPI_specs.json and
docs/dependency-graphs/PurchaseOrderAPI_dependency_graph.dot to generate
one filled Copilot README-generation prompt per solution.

Output files are written to docs/readme-prompt/<SolutionName>.prompt.md
"""

import json
import os
import re

ROOT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

TEMPLATE_FILE = os.path.join(ROOT_DIR, 'docs', 'README_Generation_template.prompt.md')
INPUT_JSON = os.path.join(ROOT_DIR, 'docs', 'dependency-graphs', 'PurchaseOrderAPI_specs.json')
INPUT_GRAPH = os.path.join(ROOT_DIR, 'docs', 'dependency-graphs', 'PurchaseOrderAPI_dependency_graph.dot')
OUTPUT_DIR = os.path.join(ROOT_DIR, 'docs', 'readme-prompt')
DB_SCHEMA_PATH = os.path.join(ROOT_DIR, 'docs', 'NationalApp_Dev_Master_DB-Database-Document.md')


# ---------------------------------------------------------------------------
# Graph parsing helpers
# ---------------------------------------------------------------------------

def parse_graph_edges(graph_path: str) -> dict[str, list[str]]:
    """
    Parse the .gv / Graphviz source file and return a dict mapping
    source_node -> list of raw edge lines that involve that source node.
    We store the full edge text so it can be pasted as-is into the prompt.
    """
    edges: dict[str, list[str]] = {}
    edge_re = re.compile(r'"([^"]+)"\s*->')
    try:
        with open(graph_path, 'r', encoding='utf-8') as f:
            for raw_line in f:
                line = raw_line.strip()
                # Only care about edge lines (contain "->")
                if '->' not in line:
                    continue
                m = edge_re.match(line)
                if m:
                    src = m.group(1)
                    edges.setdefault(src, []).append(line)
    except FileNotFoundError:
        print(f"[WARN] Graph file not found: {graph_path}")
    return edges


def get_graph_excerpt(solution_name: str, project_ids: list[str],
                      edges: dict[str, list[str]]) -> str:
    """
    Return only the edge lines where the source node belongs to this solution.
    """
    lines = []
    for pid in project_ids:
        for edge_line in edges.get(pid, []):
            lines.append(edge_line)
    return '\n'.join(lines) if lines else '(no edges found for this solution)'


# ---------------------------------------------------------------------------
# Table building
# ---------------------------------------------------------------------------

def build_project_table(projects: list[dict]) -> str:
    """
    Build a Markdown table matching the format described in the prompt spec.
    """
    header = (
        '| Project | ProjectId | csproj path | SDK | TargetFramework'
        ' | ProjectRefs | NuGet Packages |'
    )
    separator = (
        '|---------|-----------|-------------|-----|---------------'
        '-|-------------|----------------|'
    )
    rows = [header, separator]
    for p in projects:
        specs = p.get('project-specs', {})
        proj_refs = ', '.join(specs.get('ProjectRefs', [])) or '(none)'
        packages = ', '.join(specs.get('Packages', [])) or '(none)'
        project_path = (
            p.get('csproj_path or btproj_path or proj_path')
            or p.get('csproj_path or btproj_path')
            or p.get('csproj_path')
            or ''
        )
        row = (
            f"| {p['project']} "
            f"| {p['projectid']} "
            f"| {project_path} "
            f"| {specs.get('SDK', '')} "
            f"| {specs.get('TargetFramework', '')} "
            f"| {proj_refs} "
            f"| {packages} |"
        )
        rows.append(row)
    return '\n'.join(rows)


def render_prompt(template: str, solution_name: str, sln_path: str,
                  project_table: str, graph_excerpt: str) -> str:
    """Render the template using explicit placeholder replacement."""
    return (
        template
        .replace('{{SOLUTION_NAME}}', solution_name)
        .replace('{{SLN_PATH}}', sln_path)
        .replace('{{PROJECT_TABLE}}', project_table)
        .replace('{{DEPENDENCY_GRAPH_EXCERPT}}', graph_excerpt)
        .replace('{{DB_SCHEMA_PATH}}', DB_SCHEMA_PATH)
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    with open(TEMPLATE_FILE, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    # Load JSON
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        solutions_data: list[dict] = json.load(f)

    # Parse graph once
    edges = parse_graph_edges(INPUT_GRAPH)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    count = 0
    for solution in solutions_data:
        solution_name: str = solution['solution']
        sln_path: str = solution.get('sln_path', '')
        projects: list[dict] = solution.get('projects', [])

        project_ids = [p['projectid'] for p in projects]
        project_table = build_project_table(projects)
        graph_excerpt = get_graph_excerpt(solution_name, project_ids, edges)

        prompt_content = render_prompt(
            prompt_template,
            solution_name,
            sln_path,
            project_table,
            graph_excerpt,
        )

        # Sanitize filename — replace special characters with underscores
        safe_name = re.sub(r'[\\/:*?"<>|]', '_', solution_name)
        out_path = os.path.join(OUTPUT_DIR, f'{safe_name}.prompt.md')

        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(prompt_content)

        count += 1
        print(f"  [{count:02d}] {out_path}")

    print(f"\nDone — {count} prompt file(s) written to '{OUTPUT_DIR}'")


if __name__ == '__main__':
    main()
