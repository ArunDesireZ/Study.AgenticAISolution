import os
import glob
import xml.etree.ElementTree as ET
import json
import argparse

ROOT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def rel(path):
    """Return a Windows-style relative path from the script directory."""
    return os.path.relpath(path, start=SCRIPT_DIR).replace('/', '\\')


def get_project_details(proj_path):
    try:
        tree = ET.parse(proj_path)
        root = tree.getroot()

        # Handle both SDK-style (no namespace) and legacy MSBuild namespace
        ns_match = root.tag[1:root.tag.index('}')] if root.tag.startswith('{') else ''
        ns = f'{{{ns_match}}}' if ns_match else ''

        def find_text(tag):
            el = root.find(f'.//{ns}{tag}')
            return el.text if el is not None else None

        sdk = root.attrib.get('Sdk', 'Unknown')
        target_framework = find_text('TargetFramework') or find_text('TargetFrameworks')
        target_framework_version = find_text('TargetFrameworkVersion')
        nullable = find_text('Nullable')
        is_test = find_text('IsTestProject')

        # Project-to-project references
        project_refs = [
            os.path.basename(pr.attrib['Include'])
            for pr in root.findall(f'.//{ns}ProjectReference')
            if 'Include' in pr.attrib
        ]

        # NuGet package references
        package_refs = [
            pkg.attrib['Include']
            for pkg in root.findall(f'.//{ns}PackageReference')
            if 'Include' in pkg.attrib
        ]

        # Assembly references (external DLLs and GAC)
        assembly_refs = []
        for ref in root.findall(f'.//{ns}Reference'):
            include = ref.attrib.get('Include', '')
            # Use only the assembly name portion (before any comma/version info)
            name = include.split(',')[0].strip()
            if name:
                assembly_refs.append(name)

        return {
            "SDK": sdk,
            "TargetFramework": target_framework or target_framework_version,
            "Nullable": nullable,
            "IsTestProject": is_test,
            "ProjectRefs": project_refs,
            "Packages": package_refs,
            "AssemblyRefs": assembly_refs,
        }
    except Exception as e:
        return {"error": f"Error reading {proj_path}: {e}"}


def parse_sln_projects(sln_path):
    """Yield project paths for each .csproj/.btproj/.proj in the solution file."""
    sln_dir = os.path.dirname(sln_path)
    with open(sln_path, encoding='utf-8', errors='ignore') as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith('Project('):
                parts = line.split(',')
                if len(parts) >= 2:
                    proj_rel = parts[1].strip().strip('"')
                    proj_rel_lower = proj_rel.lower()
                    if proj_rel_lower.endswith('.csproj') or proj_rel_lower.endswith('.btproj') or proj_rel_lower.endswith('.proj'):
                        proj_abs = os.path.normpath(os.path.join(sln_dir, proj_rel))
                        yield proj_abs


def build_output_json_path(source_dir):
    source_name = os.path.basename(os.path.normpath(source_dir))
    return os.path.join(SCRIPT_DIR, '..', 'docs', 'dependency-graphs', f'{source_name}_specs.json')



def parse_args():
    parser = argparse.ArgumentParser(
        description='Generate project specs JSON from all .sln files under a source directory.'
    )
    parser.add_argument(
        'source_dir',
        help='Source directory containing one or more solution files (.sln). Can be absolute or relative to repository root.'
    )
    return parser.parse_args()


def main():
    args = parse_args()
    source_dir = args.source_dir
    if not os.path.isabs(source_dir):
        source_dir = os.path.normpath(os.path.join(ROOT_DIR, "ws", source_dir))

    output_json = build_output_json_path(source_dir)

    if not os.path.isdir(source_dir):
        raise FileNotFoundError(f'Source directory not found: {source_dir}')

    os.makedirs(os.path.dirname(output_json), exist_ok=True)

    solutions = []
    sln_files = sorted(glob.glob(os.path.join(source_dir, '**', '*.sln'), recursive=True))

    for sln_path in sln_files:
        sln_name = os.path.basename(sln_path)
        sln_base = sln_name[:-4] if sln_name.endswith('.sln') else sln_name

        projects = []
        for proj_abs in parse_sln_projects(sln_path):
            proj_filename = os.path.basename(proj_abs)
            proj_base, _ = os.path.splitext(proj_filename)

            specs = get_project_details(proj_abs)
            proj_key = "csproj_path or btproj_path or proj_path"

            projects.append({
                "project": proj_base,
                "projectid": f"{sln_base}.{proj_base}",
                proj_key: rel(proj_abs),
                "project_folder": rel(os.path.dirname(proj_abs)),
                "dependencies": {
                    "project_refs": specs.get("ProjectRefs", []),
                    "packages": specs.get("Packages", []),
                    "assembly_refs": specs.get("AssemblyRefs", []),
                },
                "project-specs": specs
            })

        solutions.append({
            "solution": sln_base,
            "sln_path": rel(sln_path),
            "projects": projects
        })

    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(solutions, f, indent=4)

    print(f"Found {len(solutions)} solutions.")
    print(f"Output written to: {output_json}")


if __name__ == '__main__':
    main()
