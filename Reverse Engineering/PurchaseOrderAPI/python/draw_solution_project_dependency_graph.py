import json
import os
import argparse
from graphviz import Digraph


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def build_paths(repo_name):
    base_dir = os.path.join(SCRIPT_DIR, '..', 'docs', 'dependency-graphs')
    input_json = os.path.join(base_dir, f'{repo_name}_specs.json')
    output_graph = os.path.join(base_dir, f'{repo_name}_dependency_graph')
    output_dot = os.path.join(base_dir, f'{repo_name}_dependency_graph.dot')
    return input_json, output_graph, output_dot

def parse_args():
    parser = argparse.ArgumentParser(
        description='Draw solution/project dependency graph from generated specs JSON.'
    )
    parser.add_argument(
        'repo_name',
        help='Repository name used to resolve input/output file names.'
    )
    return parser.parse_args()


def normalize_project_ref(ref_name):
    """Return a project reference name without known project-file extensions."""
    ref_lower = ref_name.lower()
    for ext in ('.csproj', '.btproj', '.proj'):
        if ref_lower.endswith(ext):
            return ref_lower[:-len(ext)]
    return ref_lower


def main():
    args = parse_args()
    input_json, output_graph, output_dot = build_paths(args.repo_name)

    if not os.path.isfile(input_json):
        raise FileNotFoundError(f'Specs JSON not found: {input_json}')

    with open(input_json, 'r', encoding='utf-8') as f:
        solutions_data = json.load(f)

    # First pass: build lookup maps
    # project_name -> list of project_ids (same name can appear in multiple solutions)
    project_map = {}   # bare project name -> project_id (last-writer-wins for cross-solution refs)
    projects = {}      # project_id -> { solution, dependencies }

    for solution in solutions_data:
        solution_name = solution['solution']
        for project in solution.get('projects', []):
            project_id = project['projectid']
            project_name = project['project']
            deps = project.get('dependencies', {})
            projects[project_id] = {
                'solution': solution_name,
                'label': project_name,
                'project_refs': deps.get('project_refs', []),
                'packages': deps.get('packages', []),
                'assembly_refs': deps.get('assembly_refs', []),
            }
            # Register both bare name and project-file variants for lookup.
            for key in (project_name,
                        f"{project_name}.csproj",
                        f"{project_name}.btproj",
                        f"{project_name}.proj"):
                project_map[key.lower()] = project_id

    # Group projects by solution for subgraph clustering
    solution_projects = {}
    for project_id, details in projects.items():
        solution_projects.setdefault(details['solution'], []).append(project_id)

    dot = Digraph(comment='Solution Project Dependency Graph', format='png')
    dot.attr(rankdir='LR', fontsize='10')

    # Create solution subgraphs with project nodes
    for solution_name, proj_ids in solution_projects.items():
        with dot.subgraph(name=f'cluster_{solution_name}') as sub:
            sub.attr(label=solution_name, style='rounded', color='lightgrey', fontsize='12')
            for project_id in proj_ids:
                label = projects[project_id]['label']
                sub.node(project_id, label, shape='box', style='filled', fillcolor='lightyellow')

    # Second pass: add edges
    external_assembly_nodes = set()
    package_nodes = set()

    for project_id, details in projects.items():
        # Project-to-project references (solid edges)
        for ref in details['project_refs']:
            ref_bare = normalize_project_ref(ref)
            target = project_map.get(ref.lower()) or project_map.get(ref_bare)
            if target:
                dot.edge(project_id, target, color='steelblue')
            else:
                # External project reference — show as dashed node
                ext_proj_id = f'extproj_{ref_bare}'
                if ext_proj_id not in external_assembly_nodes:
                    dot.node(ext_proj_id, ref_bare, shape='box', style='dashed', color='grey')
                    external_assembly_nodes.add(ext_proj_id)
                dot.edge(project_id, ext_proj_id, style='dashed', color='grey')

        # NuGet package references (dotted green edges)
        for pkg in details['packages']:
            pkg_id = f'pkg_{pkg}'
            if pkg_id not in package_nodes:
                dot.node(pkg_id, pkg, shape='component', style='filled', fillcolor='lightgreen', fontsize='9')
                package_nodes.add(pkg_id)
            dot.edge(project_id, pkg_id, style='dotted', color='green')

        # External assembly references — skip common BCL assemblies
        bcl = {'System', 'System.Data', 'System.Xml', 'System.Core', 'System.Web',
               'System.Windows.Forms', 'System.Drawing', 'System.ServiceModel',
               'System.Runtime.Serialization', 'System.Configuration',
               'System.Data.DataSetExtensions', 'System.Net.Http',
               'mscorlib', 'Microsoft.CSharp', 'PresentationCore', 'WindowsBase'}
        for asm in details['assembly_refs']:
            if asm in bcl:
                continue
            asm_id = f'asm_{asm}'
            if asm_id not in external_assembly_nodes:
                dot.node(asm_id, asm, shape='ellipse', style='filled',
                         fillcolor='lightsalmon', fontsize='9')
                external_assembly_nodes.add(asm_id)
            dot.edge(project_id, asm_id, style='dotted', color='orangered')

    os.makedirs(os.path.dirname(output_graph), exist_ok=True)
    with open(output_dot, 'w', encoding='utf-8') as f:
        f.write(dot.source)
    print(f"Total solutions : {len(solution_projects)}")
    print(f"Total projects  : {len(projects)}")
    print(f"DOT graph written to: {output_dot}")


if __name__ == '__main__':
    main()
