# Output, Rules, and Known Limitations

## Output
`agents.projectSpecs.output` — a JSON array (indent 4), one entry per `.sln`:

```json
[
    {
        "solution": "<sln file name without .sln>",
        "sln_path": "<path relative to python, backslashes>",
        "projects": [
            {
                "project": "<project file name without extension>",
                "projectid": "<solution>.<project>",
                "csproj_path or btproj_path or proj_path": "<relative path to project file>",
                "project_folder": "<relative path to project folder>",
                "dependencies": {
                    "project_refs": ["<ProjectReference file names>"],
                    "packages": ["<PackageReference names>"],
                    "assembly_refs": ["<Reference assembly names, version info stripped>"]
                },
                "project-specs": {
                    "SDK": "<Sdk attribute or 'Unknown'>",
                    "TargetFramework": "<TargetFramework(s) or TargetFrameworkVersion>",
                    "Nullable": "<value or null>",
                    "IsTestProject": "<value or null>",
                    "ProjectRefs": [], "Packages": [], "AssemblyRefs": []
                }
            }
        ]
    }
]
```

Notes:
- The key `"csproj_path or btproj_path or proj_path"` is a literal string emitted by the script. Do not rename it.
- Only `.csproj`, `.btproj`, and `.proj` entries in the `.sln` are included.
- If a project file cannot be parsed, `project-specs` is `{"error": "Error reading <path>: <reason>"}`.
- All `*_path` / `*_folder` values are relative to the `python` folder (e.g. `..\src\...`).
- `{{SourceName}}` is the last segment of the source directory; `{{SolutionName}}` comes from the file `common.paths.solutionConfig` (see SKILL.md).

## Rules
- Never hand-edit the generated JSON; always regenerate by re-running the script.
- Do not modify `generate_solution_project_specs.py` to change output; the agent must produce exactly what the script produces.
- Pass an absolute source directory; a relative one is resolved under `<repo root>\ws\` which does not exist here.
- Re-running overwrites the existing `{{SourceName}}_specs.json` for the same directory name.
- If the script raises, report the exact traceback — do not fabricate results.

## Known Limitations
- `Found 0 solutions.` means no `.sln` exists under the source directory; report it rather than retrying.
- The script scans `**/*.sln` recursively, including `bin/`/`obj/`/`TestResults/` folders if they contain `.sln` files.
- `Nullable`/`IsTestProject` are `null` when the property is absent from the project file.
