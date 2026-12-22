Generate the README-generation prompt file for the solution named by `SolutionName` in the solution config file (agents.readme.solutionConfig). Runs the existing script (agents.readme.script) unchanged to produce the prompt file (agents.readme.promptOutput), then executes that prompt to write one README per project into agents.readme.readmeDir. Use whenever the user asks for the README prompt or README generation.

Generate README Prompt

The solution name is never hard-coded. It is read from `SolutionName` in the file `agents.readme.solutionConfig`; below, `<SolutionName>` means that value.

Produces the file `agents.readme.promptOutput` (by the script) and one `agents.readme.readmeDir`/`<project-name>.README.md` per project (by the agent, Step 3).

Files involved
| Role | Path (relative to repo root) | Editable? |
|---|---|---|
| Config (script input) | `agents.readme.solutionConfig` | No |
| Script | `agents.readme.script` | NO. Never modify. |
| Prompt template (script input) | .agents/skills/generate-readme-agent/references/README_Generation_template.prompt.md | No |
| Specs (script input) | `agents.readme.inputs.specsGlob` | See Step 1 |
| Dependency graph (script input) | `agents.readme.inputs.dependencyGraphGlob` | No |
| DB schema (script input) | `agents.readme.inputs.databaseDocGlob` | No |
| Script's own output | `agents.readme.promptOutput` | Script output only |

Where ROOT_DIR is

The script sets `ROOT_DIR` to one folder above its own folder, which is the repo root (this workspace folder). All inputs and outputs resolve under the repo root and are named by `agents.readme.inputs`, `agents.readme.template` and `agents.readme.promptOutput`. There is no dependency on any `RE-Analysis/` folder.

The agent must therefore:
1. Confirm the files listed above exist at those repo-root-relative paths before running the script.
2. If any is missing, stop and ask the user. Do not edit the script. Report exactly which file is missing and its expected path.

Step 1: Preflight

Read `SolutionName` from the file `agents.readme.solutionConfig`; stop if the file or key is missing. Confirm every file above exists (script, config, the script inputs, the output template). Create the folder of `agents.readme.promptOutput` if missing. Stop and name any missing input.

The script selects the solution from the specs JSON by `SolutionName`, so the JSON must contain an entry whose `solution` equals it. If it is missing, do not change the script. Tell the user to add the entry (or regenerate the specs JSON via `project-specs-agent`) instead of fabricating one.

Step 1b: Context check

Run `python <common.context.script> readme check`. If it prints `STATUS: UNCHANGED`, stop: do not run the script or rewrite READMEs; report the existing paths and the printed summary. Otherwise note `AFFECTED_PROJECTS` (`ALL` or project names) and rewrite only those projects' READMEs in Step 3. The check saves the previous prompt and READMEs for Step 3b.

Step 2: Generate the prompt

From the repo root, with no arguments and no changes:
```powershell
python <agents.readme.script>
```
Expected: one `[01] ...prompt.md` line and a final `Done — 1 prompt file(s) written`. If the script fails, report the full error and stop.

Output is written directly to `agents.readme.promptOutput` — no copy step is needed (unlike the architecture agent, this script already writes to the final prompt folder).

Step 3: Generate the READMEs

Read `agents.readme.promptOutput` in full and execute it. For each project in its table, read the project's actual source and write `agents.readme.readmeDir`/`<project-name>.README.md` with the six sections the prompt defines. Follow its grounding rules: cite file paths and use `[TODO:VERIFY:...]` for anything not verified in source. Overwrite existing READMEs for the same project. Do not modify application source.

Step 3b: Context update

Run `python <common.context.script> readme update`. It appends an "Agent Change Log" section to each changed README (between `CONTEXT-CHANGELOG` markers, history kept) and rewrites the readme context file. Do not edit either by hand.

Step 4: Report

Post the prompt path, each README path written, and every `[TODO]` marker, or `BLOCKED - <reason>`. Stop here: do not invoke scoring-agent.

Common failure modes
- Editing the Python script to "fix" a path or change where it writes.
- Writing READMEs without reading each project's source first.
