"""
agent_context.py

Context memory for the analysis agents. Each agent gets one context.md (context/<agent>/context.md)
that records what its output was built from (SHA-256 of every input), a summary of that output, and a
change log. Agents use it to skip regeneration when nothing changed and to append a change log to the
final document when something did.

Agents (config: common.context and the matching entry under agents.*)
    project-specs      {RepoName}_specs.json              change log in context.md only (JSON is parsed by scripts)
    dependency-graph   {RepoName}_dependency_graph.dot    change log appended as // comments
    architecture       {SolutionName}.architecture.md     change log appended as a section
    callgraph          {SolutionName}.callgraph.json      change log in context.md only
    database           {DatabaseName}-Database-Document.md  change log appended; inputs = schema signature from the DB
    readme             readme prompt + one README per project  change log appended to each README
    code-analysis      {ApiName}-Architecture.md          change log appended as a section
    usecases           usecases/UC-*/<four documents>     change log in context.md only (keeps the scored documents clean)
    validator-golden-set  Golden Set index, rules JSON and .docx   change log in context.md only (Phase 1)
    validator-reports  docs/ValidatorDoc reports (.json, .docx)   change log in context.md only (Phase 2)
    scoring            {SolutionName}.scoring.md/.json/.pdf  change log in context.md only (JSON schema and PDF stay exact)
    rea                docs/rea/*.md                      change log in context.md only (keeps the reports clean)

Usage (from the repo root; standard library only)
    python python/agent_context.py <agent> check     # STATUS: UNCHANGED | CHANGED | NO_CONTEXT | OUTPUT_MISSING | SIGNATURE_REQUIRED
    ... run the generator only if STATUS is not UNCHANGED ...
    python python/agent_context.py <agent> update    # diff old vs new output, append change log, rewrite context.md

Options: --repo-name, --solution, --api-name (defaults: repo folder name, solution.config.json, derived from code)
         --offline (database update only: baseline an existing document when the database is unreachable)
"""

from __future__ import annotations

import argparse
import difflib
import fnmatch
import glob
import hashlib
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, ".."))
CONFIG_PATH = os.path.join(ROOT_DIR, "agents.config.json")
SOLUTION_CONFIG_PATH = os.path.join(ROOT_DIR, "solution.config.json")

STATE_START, STATE_END = "<!-- CONTEXT-STATE:START -->", "<!-- CONTEXT-STATE:END -->"
SNAPSHOT_NAME = ".previous-output"
MAX_LIST = 15          # files listed per change group
MAX_SECTIONS = 40      # sections listed in a markdown diff
MAX_DIFF_LINES = 6     # changed lines shown per modified section
MAX_CALL_LINES = 150   # lines kept from a call-graph diff


class SignatureRequired(Exception):
    """The database schema signature file is missing or stale."""


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def fail(msg: str) -> None:
    raise SystemExit(f"[ERROR] {msg}")


def load_json(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        fail(f"Cannot read {path}: {exc}")
    return {}


def need(container: dict, key: str, where: str):
    if key not in container or container[key] in (None, "", [], {}):
        fail(f"Missing '{where}.{key}' in {CONFIG_PATH}")
    return container[key]


CONFIG = load_json(CONFIG_PATH)
CTX = need(need(CONFIG, "common", ""), "context", "common")
CTX_ROOT = need(CTX, "root", "common.context")
CTX_FILE = need(CTX, "fileName", "common.context")
SKIP_DIRS = set(need(CTX, "skipDirs", "common.context"))
EXCLUDE_TOP = set(need(CTX, "excludeTopLevelDirs", "common.context"))
MAX_ENTRIES = int(need(CTX, "maxChangeLogEntries", "common.context"))
MARKER = need(CTX, "changeLogMarker", "common.context")
AGENTS = need(CONFIG, "agents", "")

# Built-in definition of the rea agent; an optional agents.rea block in agents.config.json overrides any key.
REA_DEFAULTS = {
    "skills": {
        "techFlow": ".agents/skills/classic-tech-flow/SKILL.md",
        "businessOverview": ".agents/skills/classic-business-overview/SKILL.md",
    },
    "templates": {"businessOverview": ".agents/skills/classic-business-overview/assets/BusinessOverview-Template.md"},
    "inputs": {"databaseDocGlob": "docs/*Database-Document.md"},
    "settings": {"skipDirs": ["UnitTests"]},
    "output": {"glob": "docs/rea/*.md"},
}


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def rel(path: str) -> str:
    return os.path.relpath(path, ROOT_DIR).replace("\\", "/")


def absp(relpath: str) -> str:
    return os.path.normpath(os.path.join(ROOT_DIR, relpath.replace("\\", os.sep)))


def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def write_text(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def sha_file(path: str, strip_log: bool = False) -> str:
    """SHA-256 with CRLF normalised; generated change-log blocks are ignored when strip_log is set."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return "MISSING"
    if strip_log and path.lower().endswith((".md", ".dot")):
        data = strip_changelog(data.decode("utf-8", errors="replace")).encode("utf-8")
    return sha_bytes(data)


def glob_repo(pattern: str) -> List[str]:
    return sorted(glob.glob(absp(pattern))) if pattern else []


def glob_rec(pattern: str) -> List[str]:
    """Repo-relative files matching a (possibly '**') pattern, minus skipped folders."""
    out = []
    for p in glob.glob(absp(pattern), recursive=True):
        r = rel(p)
        if os.path.isfile(p) and not (set(r.split("/")) & SKIP_DIRS):
            out.append(r)
    return sorted(out)


def walk(match) -> List[str]:
    """Repo-relative files under the repo root whose file name satisfies `match`, minus skipped folders."""
    out: List[str] = []
    for dp, dn, fn in os.walk(ROOT_DIR):
        if os.path.normpath(dp) == ROOT_DIR:
            dn[:] = [d for d in dn if d not in EXCLUDE_TOP]
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        out += [rel(os.path.join(dp, n)) for n in fn if match(n)]
    return sorted(out)


def tree_files(folder: str, match) -> List[str]:
    """Like walk() but for one repo-relative folder, including folders walk() excludes."""
    out: List[str] = []
    for dp, dn, fn in os.walk(absp(folder)):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        out += [rel(os.path.join(dp, n)) for n in fn if match(n)]
    return sorted(out)


def source_inputs() -> set:
    return set(walk(lambda n: n.lower().endswith((".cs", ".csproj", ".sln"))
                    or bool(re.match(r"appsettings.*\.json$", n, re.I)) or n.lower() == "nuget.config"))


def sln_projects(sln_abs: str) -> List[str]:
    base = os.path.dirname(sln_abs)
    found: List[str] = []
    for line in read_text(sln_abs).splitlines():
        if line.strip().startswith("Project("):
            parts = line.split(",")
            if len(parts) >= 2:
                p = parts[1].strip().strip('"')
                if p.lower().endswith((".csproj", ".btproj", ".proj")):
                    full = os.path.normpath(os.path.join(base, p.replace("\\", os.sep)))
                    if os.path.isfile(full):
                        found.append(rel(full))
    return found


# ---------------------------------------------------------------------------
# Change-log block inside generated documents
# ---------------------------------------------------------------------------

def strip_changelog(text: str) -> str:
    text = re.sub(rf"\n?<!-- {MARKER}:START -->.*?<!-- {MARKER}:END -->\n?", "\n", text, flags=re.S)
    text = re.sub(rf"\n?// {MARKER}:START\n.*?// {MARKER}:END\n?", "\n", text, flags=re.S)
    return text.rstrip("\n") + "\n"


def sanitize(text: str) -> str:
    """Keep quoted lines from being counted as unresolved markers in the document."""
    return text.replace("[TODO", "(TODO").replace("[NOT FOUND", "(NOT FOUND")


def append_changelog(path: str, mode: str, entries_md: str) -> None:
    if mode == "none" or not entries_md.strip():
        return
    with open(path, "rb") as f:
        raw = f.read()
    bom, crlf = raw.startswith(b"\xef\xbb\xbf"), b"\r\n" in raw  # keep the file's encoding so its hash stays stable
    text = strip_changelog(read_text(path))
    if mode == "dot":
        lines = ["// " + l if l else "//" for l in entries_md.strip().splitlines()]
        text += f"// {MARKER}:START\n" + "\n".join(lines) + f"\n// {MARKER}:END\n"
    else:
        text += (f"\n<!-- {MARKER}:START -->\n## Agent Change Log\n\n"
                 f"{entries_md.strip()}\n<!-- {MARKER}:END -->\n")
    data = text.replace("\n", "\r\n" if crlf else "\n").encode("utf-8")
    with open(path, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + data)


# ---------------------------------------------------------------------------
# Agent definitions
# ---------------------------------------------------------------------------

def solution_name(cli: str) -> str:
    if cli:
        return cli
    name = load_json(SOLUTION_CONFIG_PATH).get("SolutionName", "") if os.path.isfile(SOLUTION_CONFIG_PATH) else ""
    if name:
        return name
    slns = glob.glob(os.path.join(ROOT_DIR, "*.sln"))
    if len(slns) == 1:
        return os.path.splitext(os.path.basename(slns[0]))[0]
    fail("Cannot resolve the solution name; pass --solution <name>.")
    return ""


def env_value(env_file: str, key: str) -> str:
    for line in read_text(absp(env_file)).splitlines():
        k, _, v = line.partition("=")
        if k.strip() == key:
            return v.strip().strip('"').strip("'")
    return ""


def derive_api_name(suffixes: List[str]) -> str:
    """Project name of the non-test project with controllers, minus a layer suffix, last dotted segment."""
    names = set()
    for sln in walk(lambda n: n.lower().endswith(".sln")):
        for proj in sln_projects(absp(sln)):
            stem = os.path.splitext(os.path.basename(proj))[0]
            if "test" in stem.lower():
                continue
            cs = tree_files(os.path.dirname(proj), lambda n: n.lower().endswith(".cs"))
            if any(re.search(r"\[ApiController\]|ControllerBase", read_text(absp(f))) for f in cs):
                for s in suffixes:
                    if stem.endswith(s):
                        stem = stem[: -len(s)]
                        break
                names.add(stem.split(".")[-1])
    if len(names) != 1:
        fail(f"Cannot derive ApiName (candidates: {sorted(names) or 'none'}); pass --api-name <name>.")
    return names.pop()


def db_signature(cfg: dict) -> Dict[str, str]:
    """Per-object fingerprints from the schema signature file the agent writes from a read-only query."""
    sig = need(cfg, "signature", "agents.database")
    path = absp(need(sig, "file", "agents.database.signature"))
    query = need(sig, "query", "agents.database.signature")
    max_age = float(need(sig, "maxAgeMinutes", "agents.database.signature"))
    problem = ""
    if not os.path.isfile(path):
        problem = "schema signature file is missing"
    elif (time.time() - os.path.getmtime(path)) / 60 > max_age:
        problem = f"schema signature file is older than {max_age:g} minutes"
    if problem:
        raise SignatureRequired(
            f"{problem}: {rel(path)}\nRun this read-only query on the configured database (sqlserver MCP read_query "
            f"or sqlcmd), then overwrite the file with one result row per line, unmodified:\n{query}")
    entries: Dict[str, str] = {}
    for line in read_text(path).splitlines():
        parts = line.strip().split("|")
        if len(parts) >= 3 and not line.startswith("#"):
            entries[f"db:{parts[0]} {parts[1]}"] = "|".join(parts[2:])
    if not entries:
        raise SignatureRequired(f"schema signature file has no 'TYPE|schema.name|modify_date' rows: {rel(path)}\n{query}")
    return entries


def nearest_project(path_rel: str) -> Optional[str]:
    d = os.path.dirname(absp(path_rel))
    while d.startswith(ROOT_DIR) and d != ROOT_DIR:
        proj = [f for f in os.listdir(d) if f.lower().endswith((".csproj", ".btproj", ".proj"))]
        if proj:
            return os.path.splitext(proj[0])[0]
        d = os.path.dirname(d)
    return None


def affected_projects(changes: Dict[str, List[str]]) -> List[str]:
    """Project names whose README must be regenerated; ['ALL'] when a shared input changed."""
    names = set()
    for path in changes.get("added", []) + changes.get("removed", []) + changes.get("modified", []):
        low = path.lower()
        is_source = low.endswith((".cs", ".csproj")) or bool(re.search(r"(^|/)appsettings[^/]*\.json$", low))
        if not is_source:
            return ["ALL"]
        name = nearest_project(path)
        if not name:
            return ["ALL"]
        names.add(name)
    return sorted(names)


def resolve_agent(agent: str, repo: str, solution: str, api_name: str) -> dict:
    """Return the definition of one agent: outputs, differ kind, change-log mode and tracked inputs."""
    def fmt(p: str, **extra) -> str:
        for k, v in dict(RepoName=repo, SolutionName=solution, **extra).items():
            p = p.replace("{" + k + "}", v)
        return p

    if agent == "project-specs":
        cfg = need(AGENTS, "projectSpecs", "agents")
        inputs = set(walk(lambda n: n.lower().endswith(".sln")))
        for sln in list(inputs):
            inputs.update(sln_projects(absp(sln)))
        inputs.add(need(cfg, "script", "agents.projectSpecs"))
        out = fmt(need(cfg, "output", "agents.projectSpecs"))
        return {"outputs": [out], "kind": "json", "append": "none", "inputs": sorted(inputs)}
    if agent == "dependency-graph":
        cfg = need(AGENTS, "dependencyGraph", "agents")
        inputs = [fmt(need(need(cfg, "inputs", "agents.dependencyGraph"), "specs", "agents.dependencyGraph.inputs")),
                  need(cfg, "script", "agents.dependencyGraph")]
        return {"outputs": [fmt(need(cfg, "output", "agents.dependencyGraph"))], "kind": "dot", "append": "dot",
                "inputs": sorted(inputs)}
    if agent == "architecture":
        cfg = need(AGENTS, "architecture", "agents")
        ins = need(cfg, "inputs", "agents.architecture")
        inputs = source_inputs()
        for key in ("specsGlob", "dependencyGraphGlob", "databaseDocGlob"):
            inputs.update(rel(p) for p in glob_repo(ins.get(key, "")))
        inputs.add(need(cfg, "script", "agents.architecture"))
        inputs.add(need(need(cfg, "templates", "agents.architecture"), "architecture", "agents.architecture.templates"))
        inputs.add("agents.config.json#agents.architecture")
        return {"outputs": [fmt(need(cfg, "output", "agents.architecture"))], "kind": "md", "append": "md",
                "inputs": sorted(inputs)}
    if agent == "callgraph":
        cfg = need(AGENTS, "callGraph", "agents")
        inputs = source_inputs()
        inputs.update(tree_files("CallGraphAnalyzer", lambda n: n.lower().endswith((".cs", ".csproj"))))
        inputs.add("agents.config.json#agents.callGraph")
        return {"outputs": [fmt(need(cfg, "output", "agents.callGraph"))], "kind": "callgraph", "append": "none",
                "inputs": sorted(inputs)}
    if agent == "database":
        cfg = need(AGENTS, "database", "agents")
        db = env_value(need(cfg, "envFile", "agents.database"), need(cfg, "databaseKey", "agents.database"))
        if not db:
            found = glob_repo("docs/*-Database-Document.md")
            db = os.path.basename(found[0])[: -len("-Database-Document.md")] if len(found) == 1 else ""
        if not db:
            fail("Cannot resolve the database name from agents.database.envFile.")
        return {"outputs": [fmt(need(cfg, "output", "agents.database"), DatabaseName=db)], "kind": "md",
                "append": "md", "inputs": [need(cfg, "template", "agents.database")],
                "extra": lambda: db_signature(cfg)}
    if agent == "readme":
        cfg = need(AGENTS, "readme", "agents")
        ins = need(cfg, "inputs", "agents.readme")
        inputs = source_inputs()
        for key in ("specsGlob", "dependencyGraphGlob", "databaseDocGlob"):
            inputs.update(rel(p) for p in glob_repo(ins.get(key, "")))
        inputs.update([need(cfg, "script", "agents.readme"), need(cfg, "template", "agents.readme"), "solution.config.json"])
        prompt = fmt(need(cfg, "promptOutput", "agents.readme"))
        folder = fmt(need(cfg, "readmeDir", "agents.readme"))
        pattern = need(cfg, "readmeGlob", "agents.readme")
        outputs = lambda: [prompt] + [rel(p) for p in glob_repo(f"{folder}/{pattern}")]
        return {"outputs": outputs, "kind": "md", "append": "md", "multi": True, "inputs": sorted(inputs),
                "append_files": lambda files: [f for f in files if f != prompt], "affected": affected_projects}
    if agent == "code-analysis":
        cfg = need(AGENTS, "codeAnalysis", "agents")
        api = api_name or derive_api_name(need(cfg, "layerSuffixes", "agents.codeAnalysis"))
        inputs = source_inputs()
        inputs.add(need(cfg, "template", "agents.codeAnalysis"))
        return {"outputs": [fmt(need(cfg, "output", "agents.codeAnalysis"), ApiName=api)], "kind": "md",
                "append": "md", "inputs": sorted(inputs)}
    if agent == "usecases":
        cfg = need(AGENTS, "usecases", "agents")
        ins, out = need(cfg, "inputs", "agents.usecases"), need(cfg, "output", "agents.usecases")
        skip = set(need(need(cfg, "settings", "agents.usecases"), "skipDirs", "agents.usecases.settings"))
        inputs = {f for f in source_inputs() if f.split("/")[0] not in skip}
        for key, wild in (("architectureDoc", {"ApiName": "*"}), ("callGraph", {}), ("databaseDoc", {"DatabaseName": "*"})):
            inputs.update(glob_rec(fmt(need(need(ins, key, "agents.usecases.inputs"), "path", key), **wild)))
        inputs.update(need(cfg, "skills", "agents.usecases").values())
        inputs.update(need(cfg, "templates", "agents.usecases").values())
        inputs.update(["solution.config.json", "agents.config.json#agents.usecases"])
        root, prefix = need(out, "root", "agents.usecases.output"), need(out, "idPrefix", "agents.usecases.output")
        names = list(need(out, "files", "agents.usecases.output").values())
        outputs = lambda: sorted(p for n in names for p in glob_rec(f"{root}/{prefix}-*/{n}"))
        return {"outputs": outputs, "kind": "md", "append": "none", "multi": True, "inputs": sorted(inputs)}
    if agent == "scoring":
        cfg = need(AGENTS, "scoring", "agents")
        ins, out = need(cfg, "inputs", "agents.scoring"), need(cfg, "output", "agents.scoring")
        inputs = set()
        for name in need(ins, "useCaseFiles", "agents.scoring.inputs"):
            inputs.update(glob_rec(need(ins, "useCaseGlob", "agents.scoring.inputs") + name))
        for pattern in need(ins, "validatorReportGlobs", "agents.scoring.inputs"):
            inputs.update(glob_rec(pattern))
        inputs.add(need(ins, "endpointIndexPath", "agents.scoring.inputs"))
        for key in ("sourceGlob", "testProjectGlob"):
            inputs.update(glob_rec(need(ins, key, "agents.scoring.inputs")))
        patterns = [g.lower() for g in need(ins, "configFileGlobs", "agents.scoring.inputs")]
        inputs.update(walk(lambda n: any(fnmatch.fnmatch(n.lower(), g) for g in patterns)))
        inputs.update(need(cfg, "skills", "agents.scoring").values())
        inputs.update(need(cfg, "references", "agents.scoring").values())
        script = need(cfg, "script", "agents.scoring")
        inputs.add(f"{script['scriptWorkingDirectory']}/{script['pdfExport']}")
        inputs.update(["solution.config.json", "agents.config.json#agents.scoring"])
        outs = [fmt(need(out, k, "agents.scoring.output")) for k in ("markdown", "json", "pdf")]
        return {"outputs": outs, "kind": "md", "append": "none", "multi": True, "inputs": sorted(inputs),
                "differs": {**BINARY_DIFFERS, ".json": diff_json}, "summary": summary_scoring}
    if agent == "rea":
        cfg = {**REA_DEFAULTS, **AGENTS.get("rea", {})}
        skip = set(need(cfg["settings"], "skipDirs", "agents.rea.settings"))
        inputs = {f for f in source_inputs() if f.split("/")[0] not in skip}
        inputs.update(glob_rec(need(cfg["inputs"], "databaseDocGlob", "agents.rea.inputs")))
        inputs.update(need(cfg, "skills", "agents.rea").values())
        inputs.update(need(cfg, "templates", "agents.rea").values())
        inputs.update(["solution.config.json", "agents.config.json#agents.rea"])
        pattern = need(cfg["output"], "glob", "agents.rea.output")
        return {"outputs": lambda: glob_rec(pattern), "kind": "md", "append": "none", "multi": True,
                "inputs": sorted(inputs)}
    if agent in ("validator-golden-set", "validator-reports"):
        cfg = need(AGENTS, "validator", "agents")
        skills, ins = need(cfg, "skills", "agents.validator"), need(cfg, "inputs", "agents.validator")
        gs, rp = need(cfg, "goldenSet", "agents.validator"), need(cfg, "reports", "agents.validator")
        golden = [need(gs, "indexFile", "agents.validator.goldenSet")] \
            + glob_rec(need(gs, "rulesGlob", "agents.validator.goldenSet")) \
            + glob_rec(need(gs, "documentGlob", "agents.validator.goldenSet"))
        shared = {need(cfg, "script", "agents.validator"), need(cfg, "template", "agents.validator"),
                  "agents.config.json#agents.validator", *need(cfg, "references", "agents.validator")}
        differs = {**BINARY_DIFFERS, ".json": diff_json}
        if agent == "validator-golden-set":
            inputs = {f for f in source_inputs() if f.startswith("src/")} | shared
            inputs.update(glob_rec(need(ins, "databaseDocGlob", "agents.validator.inputs")))
            inputs.update([skills["endpointDiscovery"], skills["goldenSetGenerator"]])
            return {"outputs": lambda: [p for p in golden if os.path.isfile(absp(p))], "kind": "md", "append": "none",
                    "multi": True, "inputs": sorted(inputs), "differs": differs, "summary": summary_golden}
        inputs = set(shared) | set(golden) | {skills["userStoryValidator"]}
        for pattern in need(ins, "useCaseGlobs", "agents.validator.inputs"):
            inputs.update(glob_rec(pattern))
        outputs = lambda: sorted(glob_rec(need(rp, "jsonGlob", "agents.validator.reports"))
                                 + glob_rec(need(rp, "documentGlob", "agents.validator.reports")))
        return {"outputs": outputs, "kind": "md", "append": "none", "multi": True, "inputs": sorted(inputs),
                "differs": differs, "summary": summary_reports}
    fail(f"Unknown agent '{agent}'.")
    return {}


def existing_outputs(info: dict) -> List[str]:
    outs = info["outputs"]() if callable(info["outputs"]) else info["outputs"]
    return sorted(p for p in outs if os.path.isfile(absp(p)))


def fingerprint(info: dict) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for item in info["inputs"]:
        if item.startswith("agents.config.json#"):
            block = CONFIG.get("agents", {}).get(item.split(".")[-1], {})
            result[item] = sha_bytes(json.dumps(block, sort_keys=True).encode("utf-8"))
        else:
            result[item] = sha_file(absp(item), strip_log=True)
    if info.get("extra"):
        # --offline: no live schema; the first real signature will then show every object as added.
        result.update({"db:signature": "PENDING"} if info.get("offline") else info["extra"]())
    return result


def compare_inputs(old: Dict[str, str], new: Dict[str, str]) -> Dict[str, List[str]]:
    return {
        "added": sorted(set(new) - set(old)),
        "removed": sorted(set(old) - set(new)),
        "modified": sorted(k for k in set(old) & set(new) if old[k] != new[k]),
    }


# ---------------------------------------------------------------------------
# Output differs and summaries
# ---------------------------------------------------------------------------

def spec_index(text: str) -> Tuple[set, Dict[str, dict]]:
    data = json.loads(text)
    sols, projs = set(), {}
    for s in data:
        sols.add(s.get("solution", ""))
        for p in s.get("projects", []):
            projs[p.get("projectid", p.get("project", ""))] = p.get("project-specs", {})
    return sols, projs


def diff_specs(old: str, new: str) -> List[str]:
    try:
        so, po = spec_index(old)
        sn, pn = spec_index(new)
    except ValueError:
        return ["- Output could not be parsed as JSON; no structured comparison available."]
    out = [f"- Solution added: {s}" for s in sorted(sn - so)] + [f"- Solution removed: {s}" for s in sorted(so - sn)]
    out += [f"- Project added: {p} ({pn[p].get('TargetFramework')}, {len(pn[p].get('Packages', []))} packages)" for p in sorted(set(pn) - set(po))]
    out += [f"- Project removed: {p}" for p in sorted(set(po) - set(pn))]
    for pid in sorted(set(po) & set(pn)):
        a, b = po[pid], pn[pid]
        for f in ("SDK", "TargetFramework", "Nullable", "IsTestProject"):
            if a.get(f) != b.get(f):
                out.append(f"- {pid}: {f} {a.get(f)} -> {b.get(f)}")
        for f, label in (("ProjectRefs", "project refs"), ("Packages", "packages"), ("AssemblyRefs", "assembly refs")):
            added = sorted(set(b.get(f, [])) - set(a.get(f, [])))
            removed = sorted(set(a.get(f, [])) - set(b.get(f, [])))
            if added:
                out.append(f"- {pid}: {label} added: {', '.join(added)}")
            if removed:
                out.append(f"- {pid}: {label} removed: {', '.join(removed)}")
    return out


def summary_specs(text: str) -> List[str]:
    try:
        data = json.loads(text)
    except ValueError:
        return ["Output could not be parsed as JSON."]
    out = [f"Solutions: {len(data)}; projects: {sum(len(s.get('projects', [])) for s in data)}", "",
           "| Solution | Project | TargetFramework | Project refs | Packages |", "|---|---|---|---|---|"]
    for s in data:
        for p in s.get("projects", []):
            sp = p.get("project-specs", {})
            out.append(f"| {s.get('solution')} | {p.get('project')} | {sp.get('TargetFramework')} | "
                       f"{', '.join(sp.get('ProjectRefs', [])) or '-'} | {', '.join(sp.get('Packages', [])) or '-'} |")
    return out


NODE_RE = re.compile(r'^"([^"]+)"\s*\[(.*)\]\s*$')
EDGE_RE = re.compile(r'^"([^"]+)"\s*->\s*"([^"]+)"\s*(?:\[(.*)\])?\s*$')
EDGE_KINDS = (("steelblue", "project ref"), ("green", "package"), ("orangered", "assembly"), ("grey", "external project"))


def parse_dot(text: str) -> Tuple[Dict[str, str], set]:
    labels: Dict[str, str] = {}
    edges = set()
    for raw in strip_changelog(text).splitlines():
        line = raw.strip()
        m = EDGE_RE.match(line)
        if m:
            attrs = m.group(3) or ""
            kind = next((k for c, k in EDGE_KINDS if f"color={c}" in attrs), "other")
            edges.add((m.group(1), m.group(2), kind))
            continue
        m = NODE_RE.match(line)
        if m:
            lab = re.search(r'label="([^"]*)"', m.group(2))
            labels[m.group(1)] = lab.group(1) if lab else m.group(1)
    return labels, edges


def diff_dot(old: str, new: str) -> List[str]:
    lo, eo = parse_dot(old)
    ln, en = parse_dot(new)
    name = lambda i: ln.get(i) or lo.get(i) or i
    out = [f"- Node added: {ln[i]}" for i in sorted(set(ln) - set(lo))] + [f"- Node removed: {lo[i]}" for i in sorted(set(lo) - set(ln))]
    out += [f"- Edge added ({k}): {name(a)} -> {name(b)}" for a, b, k in sorted(en - eo)]
    out += [f"- Edge removed ({k}): {name(a)} -> {name(b)}" for a, b, k in sorted(eo - en)]
    return out


def summary_dot(text: str) -> List[str]:
    labels, edges = parse_dot(text)
    counts = {k: sum(1 for e in edges if e[2] == k) for _, k in EDGE_KINDS}
    out = [f"Nodes: {len(labels)}; edges: {len(edges)} (" + ", ".join(f"{k}: {v}" for k, v in counts.items()) + ")", "",
           "Project references:"]
    out += [f"- {labels.get(a, a)} -> {labels.get(b, b)}" for a, b, k in sorted(edges) if k == "project ref"] or ["- (none)"]
    return out


def _item(x) -> str:
    return (x if isinstance(x, str) else json.dumps(x, sort_keys=True))[:160]


def _base(path: str) -> str:
    return os.path.basename((path or "").replace("\\", "/"))


def diff_callgraph(old: str, new: str) -> List[str]:
    try:
        o, n = json.loads(old), json.loads(new)
    except ValueError:
        return ["- Output could not be parsed as JSON; no structured comparison available."]
    out = []
    so, sn = o.get("summary", {}), n.get("summary", {})
    out += [f"- Summary {k}: {so.get(k)} -> {sn.get(k)}" for k in sorted(set(so) | set(sn)) if so.get(k) != sn.get(k)]
    om, nm = o.get("methods", {}), n.get("methods", {})
    out += [f"- Method added: {k} ({_base(nm[k].get('File'))})" for k in sorted(set(nm) - set(om))]
    out += [f"- Method removed: {k} ({_base(om[k].get('File'))})" for k in sorted(set(om) - set(nm))]
    for k in sorted(set(om) & set(nm)):
        a, b = om[k], nm[k]
        if a.get("Signature") != b.get("Signature"):
            out.append(f"- {k}: signature {a.get('Signature')} -> {b.get('Signature')}")
        if _base(a.get("File")) != _base(b.get("File")):
            out.append(f"- {k}: file {_base(a.get('File'))} -> {_base(b.get('File'))}")
        for field, label in (("Calls", "internal calls"), ("ExternalCalls", "external calls")):
            sa, sb = {_item(x) for x in a.get(field, [])}, {_item(x) for x in b.get(field, [])}
            if sb - sa:
                out.append(f"- {k}: {label} added: {'; '.join(sorted(sb - sa))}")
            if sa - sb:
                out.append(f"- {k}: {label} removed: {'; '.join(sorted(sa - sb))}")
    return out[:MAX_CALL_LINES] + ([f"- ... {len(out) - MAX_CALL_LINES} more changes"] if len(out) > MAX_CALL_LINES else [])


def summary_callgraph(text: str) -> List[str]:
    try:
        d = json.loads(text)
    except ValueError:
        return ["Output could not be parsed as JSON."]
    out = ["Summary: " + ", ".join(f"{k}: {v}" for k, v in d.get("summary", {}).items()), "",
           "| Source file | Methods | Internal calls | External calls |", "|---|---|---|---|"]
    per: Dict[str, List[int]] = {}
    for m in d.get("methods", {}).values():
        row = per.setdefault(_base(m.get("File")), [0, 0, 0])
        row[0] += 1
        row[1] += len(m.get("Calls", []))
        row[2] += len(m.get("ExternalCalls", []))
    out += [f"| {f} | {r[0]} | {r[1]} | {r[2]} |" for f, r in sorted(per.items())]
    return out


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


def normalise_md(text: str) -> str:
    text = strip_changelog(text)
    return "\n".join(l for l in text.splitlines() if not l.startswith("| Generated |"))


def md_sections(text: str) -> Dict[str, List[str]]:
    secs: Dict[str, List[str]] = {}
    stack: List[Tuple[int, str]] = []
    key, buf, in_code = "(preamble)", [], False

    def flush():
        k, n = key, 2
        while k in secs:
            k, n = f"{key} #{n}", n + 1
        secs[k] = buf[:]

    for line in normalise_md(text).splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = None if in_code else HEADING_RE.match(line)
        if m:
            flush()
            level = len(m.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, m.group(2)))
            key, buf = " > ".join(t for lv, t in stack if lv > 1) or m.group(2), [line]
        else:
            buf.append(line)
    flush()
    return secs


def diff_md(old: str, new: str) -> List[str]:
    so, sn = md_sections(old), md_sections(new)
    out = [f"- Section added: {k}" for k in sn if k not in so] + [f"- Section removed: {k}" for k in so if k not in sn]
    for k in sn:
        if k in so and so[k] != sn[k]:
            changes = [l for l in difflib.unified_diff(so[k], sn[k], lineterm="", n=0)
                       if l[:1] in "+-" and l[:3] not in ("+++", "---") and l[1:].strip()]
            if not changes:
                continue
            out.append(f"- Section modified: {k} (+{sum(l[0] == '+' for l in changes)}/-{sum(l[0] == '-' for l in changes)} lines)")
            for l in changes[:MAX_DIFF_LINES]:
                out.append(f"  - {'added' if l[0] == '+' else 'removed'}: {sanitize(l[1:].strip())[:200]}")
            if len(changes) > MAX_DIFF_LINES:
                out.append(f"  - ... {len(changes) - MAX_DIFF_LINES} more changed lines")
    cap = MAX_SECTIONS * (MAX_DIFF_LINES + 2)
    if len(out) > cap:
        out = out[:cap] + ["- ... diff truncated"]
    todo_delta = new.count("[TODO") - old.count("[TODO") if old else 0
    if todo_delta:
        out.append(f"- Unresolved TODO markers: {'+' if todo_delta > 0 else ''}{todo_delta}")
    return out


def summary_md(text: str) -> List[str]:
    body = normalise_md(text)
    out = []
    for field in ("Solution", "SLN Path", "Generated", "Status"):
        m = re.search(rf"^\| {field} \| (.*) \|\s*$", strip_changelog(text), re.M)
        if m:
            out.append(f"- {field}: {m.group(1)}")
    out += [f"- Unresolved markers: {body.count('[TODO')} TODO, {body.count('[NOT FOUND')} NOT FOUND", "",
            "| Section | TODO | NOT FOUND |", "|---|---|---|"]
    for k, lines in md_sections(text).items():
        if lines and lines[0].startswith("## "):
            sec = "\n".join(lines)
            out.append(f"| {k} | {sec.count('[TODO')} | {sec.count('[NOT FOUND')} |")
    return out


BINARY_EXT = (".docx", ".pdf")


def _short(value, limit: int = 100) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "..."


def _json_leaves(node, path: str, out: Dict[str, str]) -> None:
    """Flatten JSON to path -> value; list items carrying an id are keyed by it so inserts do not shift every path."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k not in ("generated_on", "finding_id"):
                _json_leaves(v, f"{path}.{k}" if path else k, out)
    elif isinstance(node, list):
        seen = set()
        for i, v in enumerate(node):
            tag = ""
            if isinstance(v, dict):
                tag = "/".join(str(v[k]) for k in ("endpoint", "rule_id", "id") if isinstance(v.get(k), (str, int)))
            tag = tag if tag and tag not in seen else str(i)
            seen.add(tag)
            _json_leaves(v, f"{path}[{tag}]", out)
    else:
        out[path] = json.dumps(node, ensure_ascii=False)


def diff_json(old: str, new: str) -> List[str]:
    try:
        lo: Dict[str, str] = {}
        ln: Dict[str, str] = {}
        _json_leaves(json.loads(old), "", lo)
        _json_leaves(json.loads(new), "", ln)
    except ValueError:
        return ["- File could not be parsed as JSON; no structured comparison available."]
    group = lambda p: p[: p.find("]") + 1] if "]" in p else p
    old_items, new_items = {group(p) for p in lo}, {group(p) for p in ln}
    out = [f"- Added: {g}" for g in sorted(new_items - old_items)] + [f"- Removed: {g}" for g in sorted(old_items - new_items)]
    mod: Dict[str, List[str]] = {}
    for p in set(lo) | set(ln):
        g = group(p)
        if g in new_items - old_items or g in old_items - new_items or lo.get(p) == ln.get(p):
            continue
        mod.setdefault(g, []).append(p)
    for g in sorted(mod):
        if g in mod[g]:
            out.append(f"- Changed {g}: {_short(lo.get(g, '(none)'))} -> {_short(ln.get(g, '(none)'))}")
            continue
        out.append(f"- Modified: {g} ({len(mod[g])} field(s))")
        for p in sorted(mod[g])[:MAX_DIFF_LINES]:
            out.append(f"  - {p[len(g):].lstrip('.')}: {_short(lo.get(p, '(none)'))} -> {_short(ln.get(p, '(none)'))}")
    return out[:MAX_CALL_LINES] + ([f"- ... {len(out) - MAX_CALL_LINES} more changes"] if len(out) > MAX_CALL_LINES else [])


BINARY_DIFFERS = {ext: (lambda o, n: ["- Binary file regenerated; content is not compared"]) for ext in BINARY_EXT}


def _load_json_file(path: str):
    try:
        return json.loads(read_text(absp(path)))
    except ValueError:
        return None


def summary_scoring(files: List[str]) -> List[str]:
    data = next((_load_json_file(f) for f in files if f.endswith(".json")), None)
    if not isinstance(data, dict):
        return summary_files(files)
    out = [f"- Overall score: {data.get('overallScore')}", f"- Readiness: {data.get('readinessLevel')}",
           f"- Status: {data.get('status')}", f"- Confidence: {data.get('confidenceLevel')}",
           f"- Decision: {_short(data.get('goNoGoDecision', ''), 200)}", "",
           "| Dimension | Score |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in data.get("dimensionScores", {}).items()]
    vi = data.get("validatorImpact", {})
    out += ["", "Validator impact: " + ", ".join(f"{k}: {v}" for k, v in vi.items())]
    return out


def summary_golden(files: List[str]) -> List[str]:
    index = next((_load_json_file(f) for f in files if f.endswith("endpoint-index.json")), None)
    if not isinstance(index, list):
        return summary_files(files)
    out = [f"Endpoints: {len(index)}", "", "| Endpoint | Document | Rules |", "|---|---|---|"]
    out += [f"| {e.get('endpoint')} | {e.get('document')} | {len(e.get('rule_ids', []))} |" for e in index]
    return out


def summary_reports(files: List[str]) -> List[str]:
    out = ["| Report | Rules evaluated | Status counts | Findings | TODO |", "|---|---|---|---|---|"]
    for f in (f for f in files if f.endswith(".json")):
        s = (_load_json_file(f) or {}).get("summary", {})
        out.append(f"| {os.path.basename(f)} | {s.get('total_rules_evaluated')} | {json.dumps(s.get('status_counts', {}))} | "
                   f"{s.get('finding_count')} {json.dumps(s.get('severity_counts', {}))} | {s.get('todo_count')} |")
    return out


def summary_files(files: List[str]) -> List[str]:
    out = ["| File | Lines | TODO | NOT FOUND |", "|---|---|---|---|"]
    for f in files:
        if f.lower().endswith(BINARY_EXT):
            out.append(f"| {f} | (binary) | - | - |")
            continue
        body = strip_changelog(read_text(absp(f)))
        out.append(f"| {f} | {len(body.splitlines())} | {body.count('[TODO')} | {body.count('[NOT FOUND')} |")
    return out


DIFFERS = {"json": (diff_specs, summary_specs), "dot": (diff_dot, summary_dot), "md": (diff_md, summary_md),
           "callgraph": (diff_callgraph, summary_callgraph)}


# ---------------------------------------------------------------------------
# context.md and snapshots
# ---------------------------------------------------------------------------

def ctx_dir(agent: str) -> str:
    return absp(f"{CTX_ROOT}/{agent}")


def snap_dir(agent: str) -> str:
    return os.path.join(ctx_dir(agent), SNAPSHOT_NAME)


def load_state(agent: str) -> Tuple[Optional[dict], str]:
    text = read_text(os.path.join(ctx_dir(agent), CTX_FILE))
    m = re.search(rf"{re.escape(STATE_START)}\s*```json\s*(.*?)\s*```\s*{re.escape(STATE_END)}", text, re.S)
    if not m:
        return None, ""
    try:
        state = json.loads(m.group(1))
    except ValueError:
        return None, ""
    if "outputs" not in state:  # older single-output format
        state["outputs"] = {state.get("output", ""): state.get("outputSha256", "")}
    log = re.search(r"^## Change Log\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return state, (log.group(1).strip() if log else "")


def load_snapshot(agent: str) -> Dict[str, str]:
    base, snaps = snap_dir(agent), {}
    for dp, _, fn in os.walk(base):
        for n in fn:
            snaps[os.path.relpath(os.path.join(dp, n), base).replace("\\", "/")] = read_text(os.path.join(dp, n))
    return snaps


def clear_snapshot(agent: str) -> None:
    path = snap_dir(agent)
    if os.path.isdir(path):
        shutil.rmtree(path)
    elif os.path.exists(path):
        os.remove(path)


def group_lines(label: str, items: List[str]) -> List[str]:
    if not items:
        return []
    shown = items[:MAX_LIST] + ([f"... +{len(items) - MAX_LIST} more"] if len(items) > MAX_LIST else [])
    return [f"- {label} ({len(items)}):"] + [f"  - {i}" for i in shown]


def build_entry(status: str, changes: Dict[str, List[str]], flat: List[str], blocks: Dict[str, List[str]], note: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"### {stamp} - {status}", ""]
    if note:
        lines.append(f"- {note}")
    for label in ("added", "removed", "modified"):
        lines += group_lines(f"Inputs {label}", changes.get(label, []))
    if blocks:
        for path, items in blocks.items():
            lines += ["", f"#### {path}"] + items
    else:
        lines += ["- Output changes:"] + (["  " + l for l in flat] or ["  - none"])
    return sanitize("\n".join(lines))


def merge_log(new_entry: str, old_log: str) -> str:
    old = [e for e in re.split(r"(?m)^(?=### )", old_log) if e.strip()]
    return "\n\n".join([new_entry.strip()] + [e.strip() for e in old][:MAX_ENTRIES - 1])


def log_for_file(log: str, path: str) -> str:
    """Rebuild the log for one file of a multi-file output from the '#### <path>' blocks."""
    kept = []
    for entry in (e for e in re.split(r"(?m)^(?=### )", log) if e.strip()):
        head, *blocks = re.split(r"(?m)^(?=#### )", entry)
        for b in blocks:
            title, _, rest = b.partition("\n")
            if title[5:].strip() == path:
                kept.append(head.strip() + "\n\n" + rest.strip())
    return "\n\n".join(kept)


def write_context(agent: str, info: dict, state: dict, summary: List[str], log: str) -> None:
    outs = list(state["outputs"])
    head = ([f"| Output | {outs[0]} |", f"| Output SHA-256 | {state['outputs'][outs[0]]} |"] if len(outs) == 1
            else [f"| Outputs | {len(outs)} files (hashes in the state block) |"])
    extra = (" If the check prints AFFECTED_PROJECTS, regenerate only the READMEs of those projects "
             "(ALL means every project)." if info.get("affected") else "")
    doc = [f"# Agent Context: {agent}", "", "| Field | Value |", "|---|---|", f"| Agent | {agent} |"] + head + [
           f"| Last updated | {state['updated']} |", f"| Tracked inputs | {len(state['inputs'])} |", "",
           "## Reuse Rule", "",
           f"Run `python python/agent_context.py {agent} check` before generating. If it reports UNCHANGED, reuse the "
           f"output and the summary below; do not run the generator. Otherwise run the generator, finish any "
           f"verification edits, then run `python python/agent_context.py {agent} update`." + extra, "",
           "## Output Summary", ""] + summary + ["", "## Change Log", "", log, "",
           "## Input Fingerprints", "", "Machine-readable; do not edit by hand.", "", STATE_START, "```json",
           json.dumps(state, indent=2), "```", STATE_END, ""]
    write_text(os.path.join(ctx_dir(agent), CTX_FILE), "\n".join(doc))


def summarize(info: dict, files: List[str]) -> List[str]:
    if info.get("summary"):
        return info["summary"](files)
    if info.get("multi") or len(files) != 1:
        return summary_files(files)
    return DIFFERS[info["kind"]][1](strip_changelog(read_text(absp(files[0]))))


def apply_changelog(info: dict, files: List[str], log: str) -> None:
    targets = info["append_files"](files) if info.get("append_files") else files
    for f in targets:
        text = log_for_file(log, f) if info.get("multi") else log
        append_changelog(absp(f), info["append"], text)


def out_hashes(files: List[str]) -> Dict[str, str]:
    return {f: sha_file(absp(f)) for f in files}


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def check(agent: str, info: dict) -> None:
    state, _ = load_state(agent)
    outs = info["outputs"]() if callable(info["outputs"]) else info["outputs"]
    print(f"AGENT: {agent}\nOUTPUT: {', '.join(outs) if len(outs) < 3 else outs[0] + f' (+{len(outs) - 1} more)'}"
          f"\nCONTEXT: {CTX_ROOT}/{agent}/{CTX_FILE}")
    try:
        current = fingerprint(info)
    except SignatureRequired as exc:
        print(f"STATUS: SIGNATURE_REQUIRED\nREASON: {exc}\nACTION: refresh the schema signature, then run check again.")
        return

    files = existing_outputs(info)
    recorded = state.get("outputs", {}) if state else {}
    changes: Dict[str, List[str]] = {}
    if state is None:
        status, reason = "NO_CONTEXT", "no context.md yet; this run creates the baseline"
    else:
        changes = compare_inputs(state.get("inputs", {}), current)
        missing = [p for p in recorded if not os.path.isfile(absp(p))]
        if missing or not files:
            status, reason = "OUTPUT_MISSING", "output file(s) missing: " + ", ".join(missing or outs)
        elif any(changes.values()):
            status, reason = "CHANGED", "inputs differ from the recorded context"
        else:
            status, reason = "UNCHANGED", "all inputs match the recorded context"
            edited = [p for p, s in recorded.items() if sha_file(absp(p)) != s]
            if edited:
                print("WARNING: output edited after the last context update (reuse as is, do not regenerate): "
                      + ", ".join(edited))

    print(f"STATUS: {status}\nREASON: {reason}")
    for label in ("added", "removed", "modified"):
        for line in group_lines(f"Inputs {label}", changes.get(label, [])):
            print(line)

    if status == "UNCHANGED":
        clear_snapshot(agent)  # drop a snapshot left by an aborted run
        print("ACTION: reuse the existing output; do NOT run the generator. Summary from context:")
        text = read_text(os.path.join(ctx_dir(agent), CTX_FILE))
        m = re.search(r"^## Output Summary\n(.*?)(?=^## )", text, re.M | re.S)
        print(m.group(1).strip() if m else "(no summary)")
        return

    if info.get("affected"):
        names = info["affected"](changes) if status == "CHANGED" else ["ALL"]
        print("AFFECTED_PROJECTS: " + ", ".join(names))

    saved = 0
    for p in files:
        dest = os.path.join(snap_dir(agent), *p.split("/"))
        if (state is not None and sha_file(absp(p)) == recorded.get(p)) or (state is None and not os.path.exists(dest)):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(absp(p), dest)
            saved += 1
    if saved:
        print(f"SNAPSHOT: {saved} previous output file(s) saved to {CTX_ROOT}/{agent}/{SNAPSHOT_NAME}")
    print("ACTION: run the generator, finish any verification edits, then run the 'update' command.")


def update(agent: str, info: dict) -> None:
    files = existing_outputs(info)
    if not files:
        fail("Output not found. Run the generator first.")
    state, old_log = load_state(agent)
    try:
        current = fingerprint(info)
    except SignatureRequired as exc:
        fail(str(exc))
    snaps = load_snapshot(agent)
    changes = compare_inputs(state.get("inputs", {}), current) if state else {}

    if state and not any(changes.values()) and not snaps:
        # Output regenerated outside the check/update flow: restore its change log from context.md.
        targets = info["append_files"](files) if info.get("append_files") else files
        needs = [f for f in targets if MARKER not in read_text(absp(f))
                 and (log_for_file(old_log, f) if info.get("multi") else old_log)]
        if info["append"] != "none" and needs:
            apply_changelog(info, files, old_log)
            state.update({"outputs": out_hashes(files), "inputs": current})
            write_context(agent, info, state, summarize(info, files), old_log)
            print("STATUS: RESTORED\nChange log re-appended to the regenerated output.")
            return
        print("STATUS: UNCHANGED\nContext already current; nothing to update.")
        return

    differ = DIFFERS[info["kind"]][0]
    flat: List[str] = []
    blocks: Dict[str, List[str]] = {}
    note = ""
    if info.get("multi"):
        if state is None:
            blocks = {p: ["- Initial baseline recorded."] for p in files}
        elif snaps:
            for p in sorted(set(snaps) | set(files)):
                old = snaps.get(p)
                new = read_text(absp(p)) if p in files else None
                if old is None:
                    blocks[p] = ["- File added"]
                elif new is None:
                    blocks[p] = ["- File removed"]
                elif normalise_md(old) != normalise_md(new):
                    file_differ = info.get("differs", {}).get(os.path.splitext(p)[1].lower(), differ)
                    blocks[p] = file_differ(old, new) or ["- Content reformatted; no section changes"]
        else:
            note = "Previous output snapshot unavailable; output changes could not be compared."
    else:
        old = snaps.get(files[0])
        if old is not None:
            flat = differ(old, read_text(absp(files[0])))
            note = "" if state else "Existing output found before the first context run; compared against it."
        else:
            note = ("Previous output snapshot unavailable; output changes could not be compared."
                    if state else "Initial baseline recorded.")
    status = "BASELINE" if state is None else "CHANGED"
    entry = build_entry(status, changes, flat, blocks, note)
    log = merge_log(entry, old_log)

    apply_changelog(info, files, log)
    new_state = {"agent": agent, "outputs": out_hashes(files),
                 "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "inputs": current}
    write_context(agent, info, new_state, summarize(info, files), log)
    clear_snapshot(agent)
    target = ("context.md only" if info["append"] == "none" else "context.md and the output document(s)")
    print(f"STATUS: UPDATED ({status})\nChange log written to {target}.")
    print(entry)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Context memory for analysis agents.")
    ap.add_argument("agent", choices=["project-specs", "dependency-graph", "architecture", "callgraph",
                                      "database", "readme", "code-analysis", "usecases", "scoring", "rea",
                                      "validator-golden-set", "validator-reports"])
    ap.add_argument("command", choices=["check", "update"])
    ap.add_argument("--repo-name", default=os.path.basename(ROOT_DIR), help="Repo folder name used in specs/graph file names")
    ap.add_argument("--solution", default="", help="Solution name (default: solution.config.json)")
    ap.add_argument("--api-name", default="", help="ApiName for code-analysis (default: derived from code)")
    ap.add_argument("--offline", action="store_true", help="database update only: baseline the existing document without a live schema signature")
    args = ap.parse_args()
    info = resolve_agent(args.agent, args.repo_name, solution_name(args.solution), args.api_name)
    info["offline"] = args.offline and args.command == "update"
    (check if args.command == "check" else update)(args.agent, info)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
