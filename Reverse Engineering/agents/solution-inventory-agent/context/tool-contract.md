# Tool contract: solution inventory

The callable tool wraps
`RE-Analysis/python/generate_solution_project_specs.py`.

## Input

- `source_directory`: existing directory containing one or more `.sln` files.

## Output

The existing script writes
`RE-Analysis/learning-docs/<source-directory-basename>_specs.json`. The agent
wrapper returns a JSON summary with output path, number of solutions, number of
projects, and individual project-file parse errors.

The generated project data may include project paths, SDK, target framework,
nullable setting, test-project marker, project references, NuGet packages,
assembly references, and project-spec parsing errors.

## Limits

- Solution discovery is based on `.sln` files found recursively.
- The existing generator supports `.csproj`, `.btproj`, and `.proj` project
  entries when parsing a solution.
- Output filenames depend on the source directory basename; different source
  directories with the same basename may target the same output path.
- This is project-file metadata, not an analysis of runtime behavior.
