---
applyTo: "**"
description: Spec-driven pipeline workflow (spec-writer → planner → task-tracker → builder) for the Order Management Application. Pipeline mechanics only — project rules and conventions live in steering.
---
 
# Spec-Driven Development — Pipeline Workflow
 
> **This file does not touch or override `.github/copilot-instructions.md`.**
> That file is client-owned and covers code-review conventions.
 
> **This file is pipeline mechanics ONLY.**
> Project-wide rules (tech stack, ask-first/never gates, anti-shortcut reminders,
> common mistakes, skill anatomy) are NOT here — they live in
> `steering/project-rules.md`, which every agent reads regardless of workflow.
> This file only describes how the four pipeline agents hand off and what each
> phase produces.
 
> **⚠️ DOES NOT APPLY TO the `codegen` agent.**
> Everything below is the multi-agent, human-gated pipeline
> (`spec-writer` → `planner` → `task-tracker` → `builder`). The `codegen` agent is a
> single-pass alternative that collapses this pipeline into one invocation. It reads
> the same `steering/` (including `project-rules.md`) and consults the same skills as
> reference knowledge, but does NOT run the gated phases, per-phase file outputs, or
> hand-offs described here. When operating as `codegen`, follow `.github/agents/codegen.md`.
 
---
 
## Development Lifecycle
 
```
DEFINE (spec) → PLAN → TASKS → BUILD (golden run) → VERIFY → REVIEW → SHIP
```
 
**Do NOT skip phases. Do NOT write code before DEFINE is complete.**
 
| Phase | Skill | Agent | Phase 1? |
|---|---|---|---|
| DEFINE | `spec-driven-development` | `@spec-writer` | ★ Yes |
| PLAN | `planning-and-task-breakdown` | `@planner` | ★ Yes |
| TASKS | `planning-and-task-breakdown` | `@task-tracker` | ★ Yes |
| BUILD | `incremental-implementation` | `@builder` | ★ Yes |
| VERIFY | `debugging-and-error-recovery` | `@builder` | ★ Yes |
| REVIEW | `code-review-and-quality` | `@code-reviewer` | 2 |
| SHIP | `shipping-and-launch` | — | 2 |
 
> **Phase 1:** Only the four ★ agents are active. Phase 2 agents exist in
> `.github/agents/` but are not part of the Phase 1 workflow.
 
---
 
## Skill-Driven Execution (pipeline agents)
 
Each pipeline phase reads its `SKILL.md` and follows that skill's gated steps.
(The `codegen` agent, by contrast, reads skills as reference and does not run their
gated steps — see its agent file.)
 
| User intent | Skill / Agent | Phase |
|---|---|---|
| New feature, unclear requirements | `@spec-writer` / `spec-driven-development` | ★ 1 |
| Break down work, create PLAN.md | `@planner` / `planning-and-task-breakdown` | ★ 1 |
| Implement tasks (golden run) | `@builder` / `incremental-implementation` | ★ 1 |
| Write tests, fix a bug | `@builder` / `test-driven-development` | ★ 1 |
| Create TASKS.md from PLAN.md | `@task-tracker` | ★ 1 |
| Tests fail, build breaks | `debugging-and-error-recovery` | ★ 1 |
| Code review before merge | `@code-reviewer` / `code-review-and-quality` | 2 |
| Security audit | `@security-auditor` | 2 |
| Test coverage analysis | `@test-engineer` | 2 |
| Scan NuGet CVEs | `@vulnerability-scanner` | 2 |
| Deploy / pre-launch | `shipping-and-launch` | 2 |
 
---
 
## Agent Reference
 
Full agent definitions live only in `.github/agents/*.md` — no inline copy here.
 
| Agent | File | Role | Phase |
|---|---|---|---|
| `spec-writer` | `.github/agents/spec-writer.md` | Ask clarifying questions, write SPEC.md, stop for review | ★ 1 |
| `planner` | `.github/agents/planner.md` | Read SPEC.md + steering, targeted code lookups (max 5 files), write PLAN.md, stop | ★ 1 |
| `task-tracker` | `.github/agents/task-tracker.md` | Read PLAN.md + steering, write TASKS.md with `dotnet` verify commands, stop | ★ 1 |
| `builder` | `.github/agents/builder.md` | Write task code, run build + test golden run, mark complete only on pass | ★ 1 |
| `code-reviewer` | `.github/agents/code-reviewer.md` | Five-axis code review | 2 |
| `security-auditor` | `.github/agents/security-auditor.md` | OWASP Top 10; Fondy PCI-DSS boundary | 2 |
| `test-engineer` | `.github/agents/test-engineer.md` | Coverage analysis; missing test authoring | 2 |
| `vulnerability-scanner` | `.github/agents/vulnerability-scanner.md` | NuGet CVE scan | 2 |
| `codegen` | `.github/agents/codegen.md` | Single-pass alternative to this whole pipeline (see its file; not gated) | Utility |
 
Bracket fallback `[agent-name]` resolves to the same file as `@agent-name`.
 
---
 
## Spec-Driven Workflow (Phase 1 — Human-Gated)
 
```
@spec-writer → writes SPEC.md  → ⏸ YOU REVIEW + CLICK
      ↓  [→ Spec Approved — Create Plan]
@planner     → writes PLAN.md  → ⏸ YOU REVIEW + CLICK
      ↓  [→ Plan Approved — Create Tasks]
@task-tracker → writes TASKS.md → ⏸ YOU REVIEW + CLICK
      ↓  [→ Tasks Approved — Start Building]
@builder → writes all task code → golden run (build + test) → ⏸ PASS: YOU REVIEW + CLICK
                                                             → FAIL: keeps code, shows error, YOU DECIDE
      ↓  [→ Golden Run Passed — Done]
```
 
### What each stop produces
 
| Stop | Output file | Key content |
|---|---|---|
| After `@spec-writer` | `SPEC.md` | API contract, validation rules, test scenarios, EARS acceptance criteria, out of scope |
| After `@planner` | `PLAN.md` | Dependency-ordered phases, steering applied, files to change, risk register, `dotnet` commands |
| After `@task-tracker` | `TASKS.md` | Atomic tasks (max 5 files), steering references, `dotnet test --filter` commands, checkpoints |
| After `@builder` golden run | `TASKS.md` updated | All tasks `[x] Complete` — build + tests passed |
 
### Agent Handoff Graph
 
```
spec-writer ──→ planner           [→ Spec Approved — Create Plan]
            ──→ spec-writer       [→ Revise Spec]
 
planner ──→ task-tracker          [→ Plan Approved — Create Tasks]
        ──→ planner               [→ Revise Plan]
        ──→ spec-writer           [→ Revise Spec First]
 
task-tracker ──→ builder          [→ Tasks Approved — Start Building]
             ──→ task-tracker     [→ Revise Tasks]
             ──→ planner          [→ Revise Plan First]
 
builder ──→ code-reviewer         [→ Golden Run Passed — Done]
        ──→ builder               [→ Build/Tests Failed — Revert or Keep and Fix]
```
 
---
 
## Invoking Agents — Visual Studio 2026
 
| Method | Syntax | Example |
|---|---|---|
| `@` picker | Type `@`, select from dropdown | `@spec-writer I want to build order creation` |
| Inline | `@agent-name` prefix | `@planner SPEC.md is approved. Write PLAN.md.` |
| Bracket fallback | `[agent-name]` prefix | `[builder] TASKS.md is approved. Start Task 1.` |
 
> Agent files in `.github/agents/` register automatically when the repo is opened in
> Visual Studio 2026 with the Copilot extension (≥ v1.6). If agents do not appear in
> the `@` picker, confirm the extension version and that this file is in `.github/instructions/`.
 
### Phase 1 Quick-Start
 
```
@spec-writer I want to build: [describe feature]
@planner SPEC.md is approved. Please write PLAN.md.
@task-tracker PLAN.md is approved. Please write TASKS.md.
@builder TASKS.md is approved. Write all task code and run the golden run.
```
 
---
 
## Project Structure
 
```
.github/
  copilot-instructions.md         → Client-owned. Repo-wide code-review conventions. Do not edit.
  instructions/
    spec-driven-workflow.instructions.md   → This file. Pipeline mechanics only.
  steering/                        → Conventions + project-rules.md (read by all agents, incl. codegen)
  agents/                          → Agent persona files (single source of truth per agent)
  agents/_templates/               → spec/plan/tasks output templates (pipeline only)
  skills/                          → SKILL.md reference knowledge
 
docs/
  specs/  plans/  tasks/           → SPEC.md / PLAN.md / TASKS.md (pipeline outputs)
```
 
---
 
## Where the rules went
 
Project-wide rules that used to live in this file now live in
`steering/project-rules.md` (always-loaded, read by every agent including `codegen`):
Repository Overview, Core Rules (Always / Ask-first / Never), Anti-Shortcut reminders,
Common Mistakes Reference, and Skill Anatomy. Edit them there — not here.
 
 
