---
name: 003-user-story-validator
description: 'Phase 2 of the validator-agent. With no input, traverses the use case business-logic files (agents.validator.inputs.useCaseGlobs), matches each use case to its endpoint by content via the Golden Set index (agents.validator.goldenSet.indexFile), rates every Golden Set rule against the combined use cases of that endpoint (Covered, Partially Covered, Missing, Conflicting, Not Applicable, To Confirm), also reports business logic in the use case that has no code behind it, items missed inside the use case, improvement opportunities and a TODO list, and writes one Validation Report .docx plus a Scoring Agent JSON per endpoint in the validator reports folder (common.paths.validatorDocDir). With an explicit user story (.docx or pasted text) it validates that story instead and writes to agents.validator.reports.storyDir.'
user-invocable: true
---

# User Story Validator

## When to Use
Phase 2 (`validate-user-story`). Requires Phase 1 output: the Golden Set index (`agents.validator.goldenSet.indexFile`) and the rule documents.
- **Mode A (default):** no story input is given. Validate the use cases matching `agents.validator.inputs.useCaseGlobs`.
- **Mode B:** the user gives an absolute `.docx` path or pasted story text. Validate that story only.

## Prerequisites
- Python 3 with `python-docx`.
- Tool: `agents.validator.script`, subcommands `read` and `report`.
- Report schema and rating rules: the report schema reference of this skill (`./references/report-json-schema.md`).

## No guessing (applies to every step)
- Context (Mode A only): the validator-agent runs `python <common.context.script> validator-reports check` before it empties the validator reports folder (see "Context Memory" in the validator agent file, `agents.validator.agent.file`). If it printed `STATUS: UNCHANGED`, Mode A does not run and the existing reports are reused; an explicit user request to regenerate overrides this. Mode B has no context.
- Fresh read: do the validator-agent Fresh Start first. Read the Golden Set documents and the use case files again in this run; never reuse a match, rating or quote from earlier context or from another agent's session.
- Rate only what the evidence text says. Never fill a gap with what the code probably does, what a use case "must have meant", or what is typical.
- Every `Covered`, `Partially Covered` or `Conflicting` rating, every `unmapped_requirements` entry and every quoted gap carries `evidence_quote`: text copied **verbatim** from the evidence file. The tool checks the quote against the file and stops if it is not there.
- `Missing` is allowed only after you searched the whole evidence file; say in `evidence` which sections you searched.
- If you are in doubt (wording is ambiguous, a rule could apply either way, the Golden Set rule is itself marked `(Confirm)`, or the evidence and code seem to differ but you cannot tell which is right), do **not** choose a rating. Rate the rule `To Confirm`, explain the doubt in `gap`, and say who must confirm what in `recommendation`. Doubts that are not tied to one rule go in `todo_items`. Both appear in the TODO list of the report. Then look every TODO item up in `RE_Details.md` (see "TODO lookup in RE_Details.md").

## Mode A: Use-case folder (default)
One report per endpoint; each report combines every use case that matches the endpoint. The current layout holds one use case per endpoint, with pipeline-wide behavior (authentication, rate limiting, security headers, API documentation) written inside each use case; older layouts hold several use cases per endpoint and separate pipeline-wide use cases. The procedure is the same.

**Evidence file:** only the business-logic file in each folder matched by `agents.validator.inputs.useCaseGlobs` counts as the use case. Ignore the feature and sequence diagram files. The RE details file is never used to rate a rule; it is read only for the TODO lookup below. A folder without `BusinessLogic.md` is skipped and listed in the final report.

`BusinessLogic.md` is plain business language written as Markdown with tables. It lists the endpoint (method and route) and the request and response fields, but has no class names or code. Quotes and cited sections come from its own headings (for example "Endpoint details", "Request payload", "Response payload", "Purpose", "How it works", "Scenarios", "Rules"); a quote taken from a table row is the cell text of that row.

### Pass 1: classify each use case (one at a time, in folder-name order)
1. List the files matching `agents.validator.inputs.useCaseGlobs` (business logic). If none exist, stop and tell the user.
2. Read `agents.validator.goldenSet.indexFile`. If it is missing or empty, stop and tell the user to run Phase 1.
3. For each use case, read `BusinessLogic.md` fully and take the id (`UC-007`) and title from the folder name or the document heading. Match it to Golden Set endpoints **by content**, never by a fixed folder-to-endpoint list: the purpose and "How it works" text, the resource, field and action words, and the `keywords` of each index entry. The "Endpoint details" table gives the method and route; use them only to confirm a content match, never as the sole basis.
4. Assign a scope and announce it before moving to the next use case:
   - `endpoint`: the use case describes one or more specific endpoints.
   - `all-endpoints`: the use case describes pipeline-wide behavior with no endpoint-specific purpose (authentication of requests, rate limiting, browser and transport security headers, CORS/HSTS, API documentation). It counts as evidence for the shared rules of every endpoint.
   - `unmatched`: no endpoint matches and it is not pipeline-wide. Do not create a report for it; list it in the final summary. If its endpoint exists in the code but has no Golden Set document, tell the user to run Phase 1.
   If the match is uncertain, do not pick an endpoint: list the use case as `unmatched` and add a `todo_items` entry.

### Pass 2: one report per Golden Set endpoint
For every entry in `endpoint-index.json`:
1. Read its Golden Set document with the `read` subcommand (`<common.paths.goldenSetDir>/<document>`).
2. Collect the use cases with scope `endpoint` for this endpoint plus all `all-endpoints` use cases.
3. **Rate every rule item** (code behavior against the use case). A Golden Set document has no Given/When/Then section; the items to rate are every row with an `AC-xx` id: the rows of "Business Rules and Calculations" (compare the `Logic` text), the rows of the "Outcome Matrix" (compare status, response and logging), and the rows of "Cross-Cutting Behavior" (compare each statement in `Logic`) and the rows of "Dependencies" (compare the text of "How the flow uses it": the data store, external services, settings, feature flags and shared packages the use case names or implies). Use the "End-to-End Business Flow" and "Database Logic" sections to understand a row, not as separate items. Compare each with the combined `BusinessLogic.md` text of those use cases and assign one status from the report schema:
   - `Covered`: every part of the item (everything stated in the `Logic`, status and response) is stated. Needs `evidence_quote`.
   - `Partially Covered`: some parts are stated, others absent or vague. Needs `evidence_quote` for the part that is stated.
   - `Missing`: business logic that exists in the code (the rule) is not captured anywhere in the use case.
   - `Conflicting`: the use case contradicts the rule, for example a different status code (a use case says 404 while the Golden Set says 204), message, route, parameter, field name, limit or authentication behavior. Quote the use case text and give both values in `gap`.
   - `Not Applicable`: the rule's precondition cannot occur; give the reason in `evidence`. Also use it for a "Dependencies" row of type `Shared package` whose behavior is rated in other rows (a use case is not expected to name a package); say so in `evidence`. Rate the row normally when the use case states something about the package itself.
   - `To Confirm`: in doubt, see "No guessing".
4. **Detailed recommendation for every finding** (`Partially Covered`, `Missing`, `Conflicting`). Fill all of:
   - `gap`: each missing or conflicting part of the item, and for a conflict both values (Golden Set and use case).
   - `impact` (optional but preferred): what a reader of the use case would get wrong.
   - `recommendation`: one sentence summary.
   - `recommendation_steps`: the concrete actions, in order, for example which section of `BusinessLogic.md` to change and what fact from the Golden Set to carry over.
   - `suggested_text`: proposed wording, in the plain business language of `BusinessLogic.md`, built only from the Golden Set row. No code names. If the exact value is unknown (a limit the code does not settle), write the sentence with "(to be confirmed)" and add a `todo_items` entry rather than inventing the value.
5. **Business logic in the use case with no code behind it** (`unmapped_requirements`): statements the use case makes about this endpoint that no Golden Set rule covers. Each needs `evidence_quote`, `note` (why no rule covers it) and `recommendation` (check the code and add a rule, or remove or correct the statement). Do not call it wrong: the Golden Set may be incomplete.
6. **Missed items within the use case** (`use_case_gaps`): read `BusinessLogic.md` on its own, without the Golden Set, and list what is missing or inconsistent. Check at least: purpose and users; every input and whether it is required; validation and the error for each invalid input; the normal flow; alternative and error scenarios (no data found, invalid input, unauthorised, system failure); result content and messages; limits and defaults; statements that contradict each other; terms used but never explained; vague wording ("some", "as needed"). Each entry names the use case and section, one `gap_type` from the schema, a description, and a recommendation. Add `evidence_quote` when the gap is a statement that is inconsistent or vague.
7. **Improvement opportunities** (`improvements`): where the business logic itself (in the use case, in the code behavior shown by the Golden Set, or both) could be better: unclear or risky behavior, behavior the use case flags as a known weakness, steps that could be simplified. Each entry has `area`, `observation`, `suggestion` and `basis` (`Use case`, `Code` or `Both`). State only what the evidence or Golden Set shows; if it is an opinion about something unstated, put it in `todo_items`.
8. A Golden Set endpoint with no matching use case still gets a report: every rule `Missing`, `relevance` = "No use case found for this endpoint", with the detailed recommendation fields filled from the rule.
9. Write `<agents.validator.reports.workDir>/{endpoint-id}.report.json`. `endpoint-id` is the Golden Set document name without `_Golden_Set_Rules.docx` (for example `{{HttpMethod}}_{{route-with-hyphens}}`). Set `report_type` = `use_case`, `user_story.id` = endpoint id, `user_story.title` = "Use case coverage of <METHOD route>", `user_story.source` = the list of the use case business-logic file paths used, separated by `; ` (the tool reads these files to check the quotes). Put one entry in `endpoints`, with `relevance` listing each use case and why it matched. For every result that is not `Covered`, fill `expected` with the Golden Set text concerned (the part of the row's `Logic`, status or response). Put decisions the report depends on in `open_items`. Do not write `severity`, `finding_id` or reference numbers; the tool derives them.
10. Build the outputs into `common.paths.validatorDocDir`:
   ```powershell
   python <agents.validator.script> report "<agents.validator.reports.workDir>\<endpoint-id>.report.json" --out-dir "<common.paths.validatorDocDir>"
   ```
11. Confirm the console lines `Rules evaluated`, `Status counts`, `Findings`, `Other checks`, `Report written to` and `Scoring input`. Outputs: `agents.validator.reports.jsonGlob` and `agents.validator.reports.documentGlob` (one pair per endpoint) (the id is slugged by the tool, so `_` becomes `-`). If the tool stops with `evidence_quote not found`, copy the text exactly from the file or move the point to the TODO list; never loosen the quote. If the tool reports a permission error, the `.docx` is open in another program; ask the user to close it and re-run.
12. Verify the `.docx` with the `read` subcommand.
13. After every endpoint report is built and verified, run `python <common.context.script> validator-reports update`. It diffs each report JSON by rule and finding against the previous run and rewrites the validator-reports context file. The change log is never appended to the reports. Do not edit the context file by hand.

### TODO lookup in RE_Details.md
Before building, look up every TODO item (each result rated `To Confirm` and each `todo_items` entry) in `RE_Details.md` of the use case the point comes from. This lookup never changes a rating and never replaces `BusinessLogic.md` as evidence; it only tells the reader whether the technical file already answers the question.
1. Search `RE_Details.md` for the point (the table of scenarios, the payload and DTO tables, "Eligibility Rules & Business Logic", "Error Handling", "Open Implementation Questions"). Search for the facts themselves, not for the wording of the TODO.
2. Add `re_lookup` to the item: `{ "status", "source", "outcome", "quote", "searched" }`.
   - `Settled by RE_Details.md`: the file states the answer. `outcome` says what it settles in one or two sentences; `quote` is copied verbatim from the file.
   - `Partly settled by RE_Details.md`: the file answers only part of the question. `outcome` says which part and which part remains open; `quote` is verbatim.
   - `Not settled by RE_Details.md`: the file is silent, or raises the same doubt. `outcome` says so; `searched` names the sections searched; `quote` is optional (use it when the file itself marks the point as open).
   - `Not looked up (no RE_Details.md)`: only `status` and `outcome` (the reason). Use this for a user story or a folder without the file.
3. `source` is the repo-relative path of the `RE_Details.md` used. The tool checks that the file exists and that every `quote` appears in it verbatim.
4. Do not treat a lookup as a confirmed fact. `RE_Details.md` is itself generated from the code, so a settled item still goes to a person to confirm and to update the use case; the Action Plan says "Confirm and record" for it.

### Final summary
One table: endpoint, use cases used, status counts, finding counts, counts of missed items, improvements and TODO items (with how many `RE_Details.md` settled or partly settled), output paths. Then the unmatched use cases, skipped folders and the endpoints that had no use case.

The report uses the fixed production layout described in the schema reference; do not change section order or titles per run.

## Mode B: Single story (explicit input)
Output goes to `agents.validator.reports.storyDir`; use `agents.validator.reports.storyWorkDir` for work files. The "No guessing" rules and the detailed recommendation fields apply here too.

1. **Accept the story.** Input is an absolute `.docx` path or pasted text. For a `.docx`:
   ```powershell
   python <agents.validator.script> read "<story.docx>" --out "<storyWorkDir>\<story-id>.txt" --media-dir "<storyWorkDir>\<story-id>_media"
   ```
   Read the text file and open every image with the image-view tool; screenshots may hold requirements. Take the story id (for example the ADO number) and title from the document; if absent, ask the user. Use the text file path under `agents.validator.reports.storyWorkDir` as `user_story.source` so the quotes are checked.
2. **Identify endpoints.** Read `agents.validator.goldenSet.indexFile`. Match the story to endpoints by route and resource names, field names, actions and the `keywords` of each entry. If the story names or implies no endpoint, or the index is missing or empty, stop and tell the user (run Phase 1 first or name the endpoint). Record in `relevance` why each endpoint matched.
3. **Retrieve rules.** For each matched endpoint read its document with the `read` subcommand (path: `<common.paths.goldenSetDir>/<document>`).
4. **Validate.** For every `AC-xx` row of every matched endpoint, compare the row with the story text and assign a status using the table in the report schema. Quote the story text as `evidence_quote`; for anything not Covered fill `gap`, `recommendation`, `recommendation_steps` and `suggested_text`.
5. **Find unmapped requirements, missed items, improvements and TODO items** as in Mode A steps 5 to 7.
6. **Write** `<agents.validator.reports.storyWorkDir>/{story-id}.report.json` and build the outputs:
   ```powershell
   python <agents.validator.script> report "<storyWorkDir>\<story-id>.report.json"
   ```
7. Confirm the console lines `Rules evaluated`, `Status counts`, `Other checks`, `Report written to` and `Scoring input`. Outputs: `{story-id}_Validation_Report.docx` and `.json` in `agents.validator.reports.storyDir`.
8. Verify the `.docx` with the `read` subcommand and report the status counts to the user.

## Rules
- Rate only what the story text and images (Mode B) or `BusinessLogic.md` (Mode A) say. Do not assume intent or credit unstated behavior. When in doubt, use `To Confirm`; never guess.
- Golden Set rules are the baseline; never edit them to make a use case pass.
- Every rule of every matched endpoint gets exactly one result row.
- Mode A: never guess a use-case-to-endpoint link; if the content is ambiguous, list the use case as `unmatched` and ask the user.
- Use `Not Applicable` only when the rule's precondition cannot occur for this story; give the reason in `evidence`.
- Do not change, recompute or invent scores; the Scoring Agent consumes the JSON.
- Never hand-edit the generated `.docx` or the final `.json`; edit the work JSON and re-run.
- Do not modify Golden Set documents during validation.