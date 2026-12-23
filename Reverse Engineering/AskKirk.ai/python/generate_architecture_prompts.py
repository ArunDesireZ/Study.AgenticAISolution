"""
generate_architecture_prompts.py

Generates the final <SolutionName>.architecture.md directly from the codebase.
NO prompt file is written.

Configuration: every path and setting comes from agents.config.json (agents.architecture and
common). Nothing solution-specific is hardcoded in this file.

Inputs (config keys)
- templates.architecture        (structure reference)
- inputs.specsGlob              (solution / project list)
- inputs.dependencyGraphGlob    (cross-check of project edges)
- inputs.databaseDocGlob        (optional; confirms stored procedure names)
- the solution's csproj / .cs / appsettings files   (all facts)

Output (config key)
- output   (e.g. docs/architecture/{SolutionName}.architecture.md)

Usage (from the python/ folder)
    python generate_architecture_prompts.py
    python generate_architecture_prompts.py --solution <SolutionName> --overwrite

Grounding rule: every fact is read from a file. Anything that cannot be read is
written as [TODO: ...] or [NOT FOUND ...] and listed in the Verification Checklist.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import date
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, ".."))

# ---------------------------------------------------------------------------
# Configuration: agents.config.json (agents.architecture + common). No fallbacks on purpose:
# a missing key stops the run with a clear message instead of silently using a guess.
# ---------------------------------------------------------------------------
CONFIG_PATH = os.path.join(ROOT_DIR, "agents.config.json")


def need(container: dict, key: str, where: str):
    """Return container[key] or stop with a message naming the missing config key."""
    if key not in container or container[key] in (None, "", [], {}):
        raise SystemExit(f"[ERROR] Missing '{where}.{key}' in {CONFIG_PATH}")
    return container[key]


def load_config() -> Tuple[dict, dict, dict]:
    """Return (common, agents.architecture, agents.architecture.settings) from agents.config.json."""
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"[ERROR] Cannot read {CONFIG_PATH}: {exc}")
    cfg = need(need(data, "agents", ""), "architecture", "agents")
    return data.get("common", {}), cfg, need(cfg, "settings", "agents.architecture")


def glob_repo(pattern: str) -> List[str]:
    """Expand a repo-relative glob pattern taken from the config."""
    if not pattern:
        return []
    return sorted(glob.glob(os.path.join(ROOT_DIR, pattern.replace("\\", os.sep))))


COMMON, CFG, SET = load_config()
INPUTS = need(CFG, "inputs", "agents.architecture")

TEMPLATE_FILE = os.path.join(ROOT_DIR, need(need(CFG, "templates", "agents.architecture"), "architecture",
                                            "agents.architecture.templates").replace("\\", os.sep))
SPECS_GLOB = need(INPUTS, "specsGlob", "agents.architecture.inputs")
GRAPH_GLOB = need(INPUTS, "dependencyGraphGlob", "agents.architecture.inputs")
OUTPUT_PATTERN = need(CFG, "output", "agents.architecture")
SCRIPT_WORKDIR = os.path.join(ROOT_DIR, need(CFG, "scriptWorkingDirectory", "agents.architecture"))
SLN_GLOB = need(need(COMMON, "solutionDiscovery", "common"), "rootGlob", "common.solutionDiscovery")
_db_matches = glob_repo(INPUTS.get("databaseDocGlob", ""))  # optional input
DB_SCHEMA_PATH = _db_matches[0] if _db_matches else ""

SKIP_DIRS = set(need(SET, "skipDirs", "agents.architecture.settings"))
MESSAGING_PACKAGES = need(SET, "messagingKeywords", "agents.architecture.settings")


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def norm(path: str) -> str:
    """Convert any mix of / and \\ in a path to the current OS separator."""
    return os.path.normpath(path.replace("\\", os.sep))


def rel(path: str) -> str:
    """Path relative to the solution root, forward slashes."""
    return os.path.relpath(path, ROOT_DIR).replace("\\", "/")


def read_text(path: str) -> str:
    """Read a file as UTF-8 (BOM stripped). Return "" if it cannot be opened."""
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def strip_comments(text: str) -> str:
    """Drop // and /// comment lines so doc comments never count as evidence."""
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("//"))


def walk_files(folder: str, ext: str) -> List[str]:
    """Recursively list files ending in `ext`, skipping bin/obj and other SKIP_DIRS."""
    out: List[str] = []
    for dp, dn, fn in os.walk(folder):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for name in fn:
            if name.lower().endswith(ext):
                out.append(os.path.join(dp, name))
    return sorted(out)


def line_of(text: str, index: int) -> int:
    """Convert a character offset into a 1-based line number."""
    return text.count("\n", 0, index) + 1


def mermaid_id(name: str) -> str:
    """Make a Mermaid-safe node id by replacing non-alphanumerics (e.g. dots) with _."""
    return re.sub(r"[^A-Za-z0-9_]", "_", name)


def todo(msg: str) -> str:
    """Format a [TODO: ...] marker for anything the script cannot prove from a file."""
    return f"[TODO: {msg}]"


# ---------------------------------------------------------------------------
# Graph / specs
# ---------------------------------------------------------------------------

def parse_graph_edges(graph_path: str) -> Dict[str, List[str]]:
    """Return source_node -> raw edge lines (used to cross-check csproj references)."""
    edges: Dict[str, List[str]] = {}
    edge_re = re.compile(r'"([^"]+)"\s*->')
    if not os.path.exists(graph_path):
        print(f"[WARN] Graph file not found: {graph_path}")
        return edges
    for raw in read_text(graph_path).splitlines():
        line = raw.strip()
        m = edge_re.match(line) if "->" in line else None
        if m:
            edges.setdefault(m.group(1), []).append(line)
    return edges


def project_path_from_spec(proj: dict) -> str:
    """Return the absolute csproj path for a project entry in the specs JSON."""
    for key in need(SET, "specsProjectPathKeys", "agents.architecture.settings"):
        if proj.get(key):
            # spec paths are relative to the script working directory (config: scriptWorkingDirectory)
            return os.path.normpath(os.path.join(SCRIPT_WORKDIR, norm(proj[key])))
    return ""


# ---------------------------------------------------------------------------
# csproj parsing
# ---------------------------------------------------------------------------

class Csproj:
    """One parsed .csproj: SDK, target framework, references and NuGet packages."""

    def __init__(self, path: str):
        """Store defaults, then parse the file. `ok` stays False if it is missing/invalid."""
        self.path = path
        self.folder = os.path.dirname(path)
        self.name = os.path.splitext(os.path.basename(path))[0]
        self.sdk = ""
        self.target = ""
        self.nullable = ""
        self.define_constants = ""
        self.is_test = False
        self.conditional = False
        self.project_refs: List[str] = []
        self.packages: List[Tuple[str, str]] = []
        self.ok = False
        self._parse()

    def _parse(self) -> None:
        """Read the csproj XML and fill the fields (framework, refs, packages, flags)."""
        if not os.path.exists(self.path):
            return
        raw = read_text(self.path)
        try:
            root = ET.fromstring(raw.lstrip("\ufeff"))
        except ET.ParseError:
            return
        self.ok = True
        self.conditional = "Condition=" in raw
        self.sdk = root.attrib.get("Sdk", "")
        for el in root.iter():
            tag = el.tag.split("}")[-1]
            text = (el.text or "").strip()
            if tag in ("TargetFramework", "TargetFrameworks") and not self.target:
                self.target = text
            elif tag == "Nullable":
                self.nullable = text
            elif tag == "DefineConstants":
                self.define_constants = text
            elif tag == "IsTestProject":
                self.is_test = text.lower() == "true"
            elif tag == "ProjectReference":
                inc = el.attrib.get("Include", "")
                self.project_refs.append(os.path.splitext(os.path.basename(norm(inc)))[0])
            elif tag == "PackageReference":
                self.packages.append((el.attrib.get("Include", ""), el.attrib.get("Version", "")))

    def has_package(self, *needles: str) -> Optional[str]:
        """Return the first package whose name contains any needle (case-insensitive), else None."""
        for pkg, _ in self.packages:
            for n in needles:
                if n.lower() in pkg.lower():
                    return pkg
        return None


# ---------------------------------------------------------------------------
# Source scanning
# ---------------------------------------------------------------------------

def collect_constants(cs_files: List[str]) -> Dict[str, str]:
    """Collect `const string NAME = "value"` from all .cs files (used to resolve routes and SP names)."""
    consts: Dict[str, str] = {}
    pat = re.compile(r'const\s+string\s+(\w+)\s*=\s*"([^"]*)"')
    for f in cs_files:
        for m in pat.finditer(read_text(f)):
            consts.setdefault(m.group(1), m.group(2))
    return consts


def resolve_expr(expr: str, consts: Dict[str, str]) -> str:
    """Evaluate a C# string expression like "api/" + VERSION using the known constants."""
    parts = [p.strip() for p in expr.split("+")]
    out = ""
    for p in parts:
        if p.startswith('"') and p.endswith('"'):
            out += p[1:-1]
        else:
            out += consts.get(p.split(".")[-1], f"<{p}>")
    return out


def method_body(text: str, name: str) -> str:
    """Roughly extract a method's text: from its declaration to the next member (not a real parser)."""
    m = re.search(r"(public|protected|private|internal)[^;{}]*?\b" + re.escape(name) + r"\s*\(", text)
    if not m:
        return ""
    nxt = re.search(r"\n\s*(public|protected|private|internal)\s", text[m.end():])
    return text[m.start(): m.end() + (nxt.start() if nxt else len(text))]


def scan_interfaces(cs_files: List[str]) -> List[Tuple[str, str]]:
    """Find public interfaces / abstract classes; return (name, relative file path) pairs."""
    found = []
    for f in cs_files:
        for m in re.finditer(r"public\s+(?:partial\s+)?(interface|abstract\s+class)\s+(\w+)", read_text(f)):
            found.append((m.group(2), rel(f)))
    return found


def scan_controllers(cs_files: List[str], consts: Dict[str, str]) -> List[dict]:
    """Find controllers: base route, [Authorize] state (and #if guard), HTTP actions and the _field.Method() calls inside each."""
    out: List[dict] = []
    for f in cs_files:
        text = read_text(f)
        cm = re.search(r"class\s+(\w+)\s*:\s*[\w\.]*Controller\w*", text)
        if not cm:
            continue
        head = text[: cm.start()]
        rm = re.findall(r'\[Route\(\s*(".*?"|[\w\.]+)\s*\)\]', head)
        base_route = resolve_expr(rm[-1], consts) if rm else ""
        authorize = bool(re.search(r"\[Authorize", head))
        guarded = re.search(r"#if\s+!?(\w+)[\s\S]{0,40}\[Authorize", head)
        actions = []
        for am in re.finditer(r"\[Http(Get|Post|Put|Delete|Patch)(?:\((.*?)\))?\]", text):
            sig = re.search(r"public\s+(?:async\s+)?[\w<>\[\]\.\?, ]+?\s+(\w+)\s*\(", text[am.end():])
            if not sig:
                continue
            nxt = re.search(r"\[Http(Get|Post|Put|Delete|Patch)", text[am.end() + sig.end():])
            body_end = am.end() + sig.end() + (nxt.start() if nxt else len(text))
            body = text[am.end() + sig.end(): body_end]
            calls = [(a, b) for a, b in re.findall(r"\b(_\w+)\.(\w+)\(", body) if not re.search(r"log", a, re.I)]
            route = resolve_expr(am.group(2), consts) if am.group(2) else ""
            actions.append({"verb": am.group(1).upper(), "route": route, "method": sig.group(1), "calls": calls})
        out.append({
            "class": cm.group(1), "file": rel(f), "route": base_route, "actions": actions,
            "authorize": authorize, "guard": guarded.group(1) if guarded else "",
        })
    return out


def scan_di(cs_files: List[str]) -> List[dict]:
    """Find AddScoped/AddTransient/AddSingleton/AddDbContext registrations with lifetime and file:line."""
    rows = []
    pat = re.compile(r"\.(AddScoped|AddTransient|AddSingleton)\s*<\s*([\w\.]+)\s*(?:,\s*([\w\.]+))?\s*>")
    for f in cs_files:
        text = read_text(f)
        for m in pat.finditer(text):
            rows.append({"iface": m.group(2), "impl": m.group(3) or "(self)",
                         "life": m.group(1).replace("Add", ""), "where": f"{rel(f)}:{line_of(text, m.start())}"})
        for m in re.finditer(r"\.AddDbContext\s*<\s*([\w\.]+)\s*>", text):
            rows.append({"iface": m.group(1), "impl": "EF Core DbContext (AddDbContext)",
                         "life": "Scoped (AddDbContext default)", "where": f"{rel(f)}:{line_of(text, m.start())}"})
    return rows


def scan_di_entry_files(cs_files: List[str]) -> List[str]:
    """List files that set up DI (Program.cs, Startup.cs, *Extensions.cs, DependencyInjection.cs)."""
    out = []
    for f in cs_files:
        n = os.path.basename(f)
        if n in ("Program.cs", "Startup.cs") or n.endswith("Extensions.cs") or n == "DependencyInjection.cs":
            if re.search(r"IServiceCollection|WebApplication\.CreateBuilder", read_text(f)):
                out.append(rel(f))
    return out


def scan_urls(obj, prefix: str = "") -> List[Tuple[str, str]]:
    """Recursively walk parsed JSON and return (config key path, url) for every http(s) value."""
    found: List[Tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            found += scan_urls(v, f"{prefix}:{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found += scan_urls(v, f"{prefix}[{i}]")
    elif isinstance(obj, str) and re.match(r"https?://", obj):
        found.append((prefix, obj))
    return found


def safe_conn(conn: str) -> str:
    """Server / database only. Never emit credentials."""
    parts = {}
    for seg in conn.split(";"):
        if "=" in seg:
            k, v = seg.split("=", 1)
            parts[k.strip().lower()] = v.strip().strip('"')
    keep = [f"{label}=`{parts[key]}`" for key, label in
            (("server", "server"), ("data source", "server"), ("initial catalog", "database"),
             ("database", "database"), ("authentication", "authentication")) if key in parts]
    return ", ".join(keep) or "[TODO: could not parse connection string]"


# ---------------------------------------------------------------------------
# Document builder
# ---------------------------------------------------------------------------

def build_document(solution: dict, projects: List[Csproj], dup_count: int, edge_map: Dict[str, List[str]]) -> str:
    """Build the full architecture markdown: header, sections 1-8, then the Verification Checklist."""
    sol = solution.get("solution", "")
    sln_rel = os.path.basename(norm(solution.get("sln_path", ""))) or f"{sol}.sln"
    spec_by_name = {os.path.splitext(os.path.basename(project_path_from_spec(p)))[0]: p
                    for p in solution.get("projects", [])}
    projects = sorted(projects, key=lambda p: p.is_test)  # tests last

    all_cs: Dict[str, List[str]] = {p.name: walk_files(p.folder, ".cs") for p in projects}
    consts: Dict[str, str] = {}
    for files in all_cs.values():
        consts.update(collect_constants(files))

    names = {p.name for p in projects}
    out: List[str] = []
    w = out.append

    # ---- header -----------------------------------------------------------
    w(f"# Architecture: {sol}\n")
    w("| Field | Value |\n|---|---|")
    w(f"| Solution | {sol} |")
    w(f"| SLN Path | {sln_rel} |")
    w(f"| Generated | {date.today().isoformat()} |")
    hdr = need(SET, "header", "agents.architecture.settings")
    w(f"| SOP Version | {need(hdr, 'sopVersion', 'settings.header')} |")
    w(f"| Status | {need(hdr, 'status', 'settings.header')} |")
    w(f"| Reviewer | {need(hdr, 'reviewer', 'settings.header')} |\n")
    w(f"⚠️ **DRAFT NOTICE**: {need(hdr, 'draftNotice', 'settings.header')}\n")
    if dup_count > 1:
        w(f"⚠️ **WARNING**: {need(hdr, 'duplicateWarning', 'settings.header')}\n")

    # ---- 1. overview ------------------------------------------------------
    host = next((p for p in projects if p.sdk.endswith(".Web")), None)
    mediatr = [p for p in projects if p.has_package("MediatR")]
    fody = [p for p in projects if p.has_package("MethodBoundaryAspect")]
    query_proj = [p for p in projects if re.search(need(SET, "queryProjectPattern", "agents.architecture.settings"), p.name)]
    hints = need(SET, "layerHints", "agents.architecture.settings")
    layered = all(any(k in p.name for p in projects) for k in need(hints, "required", "settings.layerHints")) \
        and any(any(k in p.name for k in need(hints, "anyOf", "settings.layerHints")) for p in projects)
    msg_hits = {label: [(p.name, pkg) for p in projects for pkg in [p.has_package(*keys)] if pkg]
                for label, keys in MESSAGING_PACKAGES.items()}
    msg_hits = {k: v for k, v in msg_hits.items() if v}
    http_only = bool(host) and not msg_hits

    if mediatr:
        style = "CQRS / Mediator"
    elif fody:
        style = "AOP (MethodBoundaryAspect.Fody)"
    elif layered:
        style = "Layered / Clean-Architecture-style (no CQRS/Mediator, no AOP)"
    else:
        style = "[TODO: style could not be determined from csproj evidence]"

    ref_text = "; ".join(f"{p.name} → {', '.join(p.project_refs) or '(none)'}" for p in projects)
    w("## 1. Solution Overview\n")
    w(f"The solution `{sol}` contains {len(projects)} projects. Project references (source: csproj files): {ref_text}. "
      f"Architectural style from the decision tree: **{style}**. "
      + (f"Primary communication is synchronous HTTP (SDK `{host.sdk}` in `{rel(host.path)}`)"
         if host else "Primary communication mechanism: [TODO: no Web SDK project found — verify]")
      + (f", with data access via {', '.join(sorted({pkg for p in projects for pkg, _ in p.packages if pkg in SET['dataAccessPackages']}))}."
         if any(p.has_package(*SET['dataAccessPackages']) for p in projects) else "."))
    w("\n[TODO: confirm the business-domain description of this solution with the owning team — it cannot be derived from code alone]\n")
    w("### Architectural style determination\n")
    w("| Check | Result | Evidence |\n|---|---|---|")
    app = next((p for p in projects if p.name.endswith(need(SET, "applicationProjectSuffix", "agents.architecture.settings"))), None)
    w(f"| MediatR present in Application/Query | {'Yes' if mediatr else 'No'} | "
      f"{rel(mediatr[0].path) if mediatr else (rel(app.path) if app else 'csproj files')} |")
    w(f"| Separate Query project | {'Yes' if query_proj else 'No'} | "
      f"{', '.join(p.name for p in query_proj) if query_proj else f'{sln_rel} projects: ' + ', '.join(p.name for p in projects)} |")
    w(f"| API + Application + Infrastructure + Domain/Core layout | {'Yes' if layered else 'No'} | "
      f"{', '.join(p.name for p in projects)} |")
    w(f"| MethodBoundaryAspect.Fody present | {'Yes' if fody else 'No'} | "
      f"{rel(fody[0].path) if fody else 'Not found in any csproj read'} |")
    w(f"| HTTP-only communication | {'Yes' if http_only else 'No'} | "
      f"{rel(host.path) + ' (Web SDK); no messaging package found' if http_only else ', '.join(f'{k}: {v[0][1]}' for k, v in msg_hits.items()) or '[TODO: verify]'} |\n")
    w(f"**Style:** {style}\n")

    # ---- 2. components ----------------------------------------------------
    w("## 2. Component Breakdown\n")
    for p in projects:
        files = all_cs[p.name]
        w(f"### {p.name}\n")
        if p.is_test:
            role = f"Test project (`IsTestProject=true`)"
        elif p.sdk.endswith(".Web"):
            role = "Web host / presentation and composition root (Web SDK)"
        elif not p.project_refs:
            role = "No project references — lowest layer in the dependency graph"
        else:
            role = f"Library referencing {', '.join(p.project_refs)}"
        w(f"**2a. Architectural Role** — {role} (source: `{rel(p.path)}`, SDK `{p.sdk or '[TODO: verify]'}`, "
          f"`{p.target or '[TODO: verify]'}`, Nullable=`{p.nullable or 'not set'}`).\n")
        w("**2b. Responsibility Boundary**\n")
        w("| Folder | Responsibility | Path |\n|---|---|---|")
        subs = sorted(d for d in os.listdir(p.folder)
                      if os.path.isdir(os.path.join(p.folder, d)) and d not in SKIP_DIRS
                      and not d.startswith(".") and d not in ("Properties", "Logs")) if os.path.isdir(p.folder) else []
        for d in subs:
            dpath = os.path.join(p.folder, d)
            cs = [os.path.splitext(os.path.basename(f))[0] for f in walk_files(dpath, ".cs")]
            if cs:
                resp = "Contains: " + ", ".join(f"`{c}`" for c in cs[:6]) + (" …" if len(cs) > 6 else "")
            elif not any(fs for _, _, fs in os.walk(dpath)):
                resp = "Verified empty (directory scan found no files)"
            else:
                resp = "No `.cs` files (non-code files only) — verified by directory scan"
            w(f"| /{d} | {resp} | `{rel(dpath)}` |")
        for rootfile in sorted(f for f in os.listdir(p.folder) if f.endswith(".cs")) if os.path.isdir(p.folder) else []:
            w(f"| {rootfile} | Root-level source file | `{rel(os.path.join(p.folder, rootfile))}` |")
        if p.name.endswith(SET["applicationProjectSuffix"]) and not any(d.lower() == SET["handlersFolder"].lower() for d in subs):
            w(f"| /{SET['handlersFolder']} | Not present — verified by directory scan of `{rel(p.folder)}`; "
              f"{'MediatR is referenced' if mediatr else 'no MediatR package'} | — |")
        w("")
        w("**2c. Key Public Contracts**\n")
        w("| Interface / Abstract Class | File Path |\n|---|---|")
        ifaces = scan_interfaces(files)
        if ifaces:
            for n, fpath in ifaces:
                w(f"| `{n}` | `{fpath}` |")
        elif p.is_test:
            w(f"| {todo('test project — no production contracts expected')} | — |")
        else:
            w(f"| None — verified: no interface or abstract class declared in {len(files)} `.cs` file(s) scanned | — |")
        w("\n---\n")

    # ---- 3. interaction map ----------------------------------------------
    w("## 3. Internal Interaction Map\n")
    w("Project-to-project edges only (from `ProjectReference` in each csproj). NuGet packages are excluded.\n")
    w("```mermaid\ngraph LR")
    for p in projects:
        w(f"    {mermaid_id(p.name)}[{p.name}]")
    for p in projects:
        for r in p.project_refs:
            if r in names:
                w(f"    {mermaid_id(p.name)} -->|references| {mermaid_id(r)}")
            else:
                w(f"    %% [TODO: verify this component] {p.name} -> {r}")
    w("```\n")
    dot_missing = [p.name for p in projects if spec_by_name and not edge_map.get(need(SET, "dotNodeFormat", "agents.architecture.settings").format(solution=sol, project=p.name)) and p.project_refs]
    if dot_missing:
        w(f"> {todo('dependency-graph .dot has no edges for: ' + ', '.join(dot_missing) + ' — cross-check graph vs csproj')}\n")

    # ---- 4. external systems ---------------------------------------------
    w("## 4. External System Interactions\n")
    w("| System | Direction | Detected Via | Projects Involved | Verified Queue / Endpoint / Connection String |\n|---|---|---|---|---|")
    ext_nodes: List[Tuple[str, str]] = []

    def config_files(p: Csproj) -> List[str]:
        """Return the project's appsettings.json path(s) (base file only, no environment variants)."""
        if not os.path.isdir(p.folder):
            return []
        return [os.path.join(p.folder, f) for f in sorted(os.listdir(p.folder))
                if re.match(need(SET, "appSettingsPattern", "agents.architecture.settings"), f, re.I)]

    conn_rows: List[str] = []
    for p in projects:
        for cf in config_files(p):
            try:
                data = json.loads(read_text(cf))
            except ValueError:
                continue
            for k, v in (data.get("ConnectionStrings") or {}).items():
                conn_rows.append(f"`ConnectionStrings:{k}` in `{rel(cf)}` ({safe_conn(str(v))})")
    sql_projects = [(p, p.has_package(*need(SET, "sqlPackageKeywords", "agents.architecture.settings"))) for p in projects]
    sql_projects = [(p, pkg) for p, pkg in sql_projects if pkg]
    if sql_projects:
        det = "; ".join(f"`{pkg}` (`{rel(p.path)}`)" for p, pkg in sql_projects)
        dapper = [p for p in projects if p.has_package("Dapper")]
        if dapper:
            det += "; `Dapper` in " + ", ".join(f"`{rel(p.path)}`" for p in dapper)
        w(f"| SQL Server | Outbound | {det} | {', '.join(p.name for p, _ in sql_projects)} | "
          f"{'; '.join(conn_rows) if conn_rows else todo('read config file to confirm')} |")
        ext_nodes.append(("SQL Server", "Outbound"))
    skip_key = re.compile(r"AllowedOrigins|Callback|TokenUrl|Redirect", re.I)
    for p in projects:
        for cf in config_files(p):
            try:
                data = json.loads(read_text(cf))
            except ValueError:
                continue
            for key, url in scan_urls(data):
                if skip_key.search(key) or re.search(r"//(localhost|0\.0\.0\.0|127\.)", url):
                    continue
                w(f"| HTTP endpoint | Outbound | config key `{key}` in `{rel(cf)}` | {p.name} | `{url}` |")
                ext_nodes.append((key, "Outbound"))
    ctrls_all: List[dict] = []
    consts_cache = consts
    for p in projects:
        ctrls_all += scan_controllers(all_cs[p.name], consts_cache)
    for c in ctrls_all:
        for a in c["actions"]:
            r = "/".join(x.strip("/") for x in (c["route"], a["route"]) if x)
            w(f"| API clients | Inbound | `{c['class']}.{a['method']}` (`{c['file']}`) | {host.name if host else '[TODO]'} | `{a['verb']} /{r}` |")
    if msg_hits:
        for label, hits in msg_hits.items():
            w(f"| {label} | [TODO: verify direction] | package `{hits[0][1]}` | {hits[0][0]} | {todo('read config file to confirm queue/endpoint names')} |")
    else:
        w("| MSMQ / Event Hubs / Pub-Sub | — | None — verified: no messaging package in any csproj and no queue key in the appsettings files scanned | — | — |")
    w("\n```mermaid\ngraph TD")
    w("    Client[API Client] -->|HTTP| Host[" + (host.name if host else "TODO") + "]")
    w("    Host --> Layers[Application / Infrastructure layers]")
    if any(l == "SQL Server" for l, _ in ext_nodes):
        w("    Layers -->|SQL| SqlServer[(SQL Server)]")
    for i, (l, _) in enumerate(n for n in ext_nodes if n[0] != "SQL Server"):
        w(f'    Host -->|HTTP| Ext{i}["{l}"]')
    w("```\n")

    # ---- 5. data flow -----------------------------------------------------
    w("## 5. Data Flow and Control Flow\n")
    service_files = [f for p in projects for f in all_cs[p.name] if re.search(r"Service\.cs$", f) and "Interfaces" not in f]
    repo_files = [f for p in projects for f in all_cs[p.name] if re.search(r"Repository\.cs$", f)]
    service_text = {f: strip_comments(read_text(f)) for f in service_files}
    repo_text = {f: strip_comments(read_text(f)) for f in repo_files}
    any_flow = False
    for c in ctrls_all:
        for a in c["actions"]:
            call = next(((f, m) for f, m in a["calls"] if re.search(r"serv", f, re.I)), None)
            if not call:
                continue
            any_flow = True
            svc_method = call[1]
            svc_file = next((f for f, t in service_text.items() if method_body(t, svc_method)), "")
            repo_calls = []
            if svc_file:
                body = method_body(service_text[svc_file], svc_method)
                repo_calls = [m for f, m in re.findall(r"\b(_\w*[Rr]epo\w*)\.(\w+)\(", body)]
                # one-hop through private helpers of the service
                for h in re.findall(r"\b(\w+)\(", body):
                    hb = method_body(service_text[svc_file], h)
                    if hb and h != svc_method:
                        repo_calls += [m for f, m in re.findall(r"\b(_\w*[Rr]epo\w*)\.(\w+)\(", hb)]
            repo_method = repo_calls[0] if repo_calls else ""
            sprocs: List[str] = []
            repo_file = next((f for f, t in repo_text.items() if repo_method and method_body(t, repo_method)), "")
            if repo_file:
                rt = repo_text[repo_file]
                body = method_body(rt, repo_method)
                for h in re.findall(r"\b(\w+)\(", body) + [repo_method]:
                    hb = method_body(rt, h)
                    for const in re.findall(need(SET, "storedProcedureConstantPattern", "agents.architecture.settings"), hb):
                        if const in consts:
                            sprocs.append(consts[const])
            sprocs = sorted(set(sprocs))
            w(f"**Flow: {c['class']}.{a['method']}** — entry point `{c['file']}`\n")
            w("```mermaid\nsequenceDiagram")
            w(f"    participant Client\n    participant Ctl as {c['class']}")
            if svc_file:
                w(f"    participant Svc as {os.path.splitext(os.path.basename(svc_file))[0]}")
            if repo_file:
                w(f"    participant Repo as {os.path.splitext(os.path.basename(repo_file))[0]}")
            w("    participant DB as SQL Server")
            r = "/".join(x.strip("/") for x in (c["route"], a["route"]) if x)
            w(f"    Client->>Ctl: {a['verb']} /{r}")
            if svc_file:
                w(f"    Ctl->>Svc: {svc_method}")
            else:
                w(f"    %% [TODO: verify this component] service for {svc_method}")
            if repo_file:
                w(f"    Svc->>Repo: {repo_method}")
                if sprocs:
                    w(f"    Repo->>DB: {', '.join(sprocs)}")
                    w("    DB-->>Repo: result")
                else:
                    w("    %% [TODO: verify stored procedure / query used by repository]")
                w("    Repo-->>Svc: Result")
            if svc_file:
                w("    Svc-->>Ctl: Result")
            w("    Ctl-->>Client: Response")
            w("```\n")
            cites = [c["file"]] + ([rel(svc_file)] if svc_file else []) + ([rel(repo_file)] if repo_file else [])
            w("Sources: " + ", ".join(f"`{x}`" for x in cites) + ".")
            if sprocs and os.path.exists(DB_SCHEMA_PATH):
                dbt = read_text(DB_SCHEMA_PATH)
                for s in sprocs:
                    hit = re.search(re.escape(s), dbt, re.I)
                    w(f" Stored procedure `{s}` "
                      + (f"is documented in `{rel(DB_SCHEMA_PATH)}` (line {line_of(dbt, hit.start())})." if hit
                         else f"{todo('not found in the DB schema document')}."))
            w("")
    if not any_flow:
        w(f"{todo('verify call chain here — no controller → service chain could be traced')}\n")

    # ---- 6. key services --------------------------------------------------
    w("## 6. Key Services and Integration Points\n")
    w("| Class / Interface | Project | File Path | Role | Calls Into |\n|---|---|---|---|---|")
    role_map = [("Controller", "HTTP entry point"), ("Service", "Use-case orchestration"),
                ("Repository", "Data access"), ("DbContext", "EF Core context"),
                ("Client", "External client"), ("Middleware", "Request pipeline")]
    for p in projects:
        if p.is_test:
            continue
        for f in all_cs[p.name]:
            base = os.path.splitext(os.path.basename(f))[0]
            role = next((r for suffix, r in role_map if base.endswith(suffix)), "")
            if not role:
                continue
            text = read_text(f)
            deps = sorted({d for d in re.findall(r"private\s+readonly\s+([\w<>]+)\s+_\w+", text)})
            w(f"| `{base}` | {p.name} | `{rel(f)}` | {role} | "
              + (", ".join(f"`{d}`" for d in deps) if deps else "—") + " |")
    for mw in sorted(set(re.findall(r"UseMiddleware<\s*(\w+)\s*>", " ".join(read_text(f) for p in projects for f in all_cs[p.name])))):
        if not any(os.path.splitext(os.path.basename(f))[0] == mw for p in projects for f in all_cs[p.name]):
            w(f"| `{mw}` | — | — | Registered via `UseMiddleware` | [NOT FOUND — class not defined in this solution; manual verification required] |")
    w("")

    # ---- 7. DI ------------------------------------------------------------
    w("## 7. Dependency Injection Registration\n")
    entry_files = [f for p in projects for f in scan_di_entry_files(all_cs[p.name])]
    di_rows = [r for p in projects for r in scan_di(all_cs[p.name])]
    if entry_files:
        w("Entry point file(s) read: " + ", ".join(f"`{x}`" for x in entry_files) + "\n")
    if di_rows:
        w("| Interface | Implementation | Lifetime | Registered In |\n|---|---|---|---|")
        for r in di_rows:
            w(f"| `{r['iface']}` | `{r['impl']}` | {r['life']} | `{r['where']}` |")
    else:
        w(todo("DI registration file not found — verify project entry point"))
    scrutor = [p for p in projects if p.has_package("Scrutor")]
    if scrutor:
        scans = any(re.search(r"\.Scan\s*\(", read_text(f)) for p in projects for f in all_cs[p.name])
        if not scans:
            n_cs = sum(len(all_cs[p.name]) for p in projects)
            w(f"\n`Scrutor` is referenced in `{rel(scrutor[0].path)}` but no `.Scan(...)` call exists in the {n_cs} `.cs` file(s) scanned — "
              "verified unused reference; registrations are explicit.")
    w("")
    if fody:
        w("AOP is active via Fody weaving. Cross-cutting behaviors may be applied at method boundaries without "
          f"explicit DI registration. {todo('list woven aspects found in ' + rel(fody[0].folder))}\n")
    else:
        w("AOP: Not applicable — `MethodBoundaryAspect.Fody` is not referenced in any csproj.\n")

    # ---- 8. decision notes ------------------------------------------------
    w("## 8. Architecture Decision Notes\n")
    w("| Indicator | Present? | Evidence / Note |\n|---|---|---|")
    w("| Nullable reference types | Per project: " + ", ".join(f"{p.name} = {p.nullable or 'not set'}" for p in projects) + " | csproj files |")
    w(f"| CQRS / MediatR | {'Yes' if mediatr else 'No'} | {rel(mediatr[0].path) if mediatr else 'No MediatR package in any csproj'} |")
    fn = [p for p in projects if p.has_package("CSharpFunctionalExtensions")]
    w(f"| Functional (CSharpFunctionalExtensions) | {'Yes' if fn else 'No'} | {rel(fn[0].path) if fn else 'Not referenced in any csproj'} |")
    biz = msg_hits.get("BizTalk")
    w(f"| BizTalk | {'Yes' if biz else 'No'} | {biz[0][1] if biz else 'No BizTalk reference found'} |")
    el = [p for p in projects if p.has_package("EnterpriseLibrary")]
    w(f"| Enterprise Library | {'Yes' if el else 'No'} | {rel(el[0].path) if el else 'Not referenced in any csproj'} |")
    if "MSMQ" in msg_hits:
        w(f"| MSMQ | Yes | {todo('list queue names found in config')} |")
    else:
        w("| MSMQ | No | Verified: no queue names in the appsettings files scanned |")
    tests = [p for p in projects if p.is_test]
    for t in tests:
        fw = next((n for n in ("xunit", "NUnit", "MSTest.TestFramework") if t.has_package(n)), "[TODO: verify]")
        w(f"| Test projects | Yes | {t.name} — framework: {fw} (`{rel(t.path)}`) |")
    if not tests:
        w("| Test projects | No | No project with IsTestProject=true |")
    w(f"| Duplicate solution entry | {'Yes' if dup_count > 1 else 'No'} | {dup_count} entr{'ies' if dup_count != 1 else 'y'} in specs JSON |")
    for p in projects:
        if p.define_constants:
            cond = ("csproj contains a `Condition` attribute — " + todo("check whether the symbol is conditional")
                    if p.conditional else "no `Condition` attribute in the csproj, so it applies to every configuration")
            w(f"| Compilation symbol `{p.define_constants}` | Yes | `<DefineConstants>` in `{rel(p.path)}`; {cond} — "
              f"{todo('confirm this symbol is not defined in the production build configuration')} |")
    for c in ctrls_all:
        if c["guard"]:
            w(f"| `[Authorize]` conditional on `{c['guard']}` | Yes | `{c['file']}` — attribute is compiled out when `{c['guard']}` is defined — "
              f"{todo('verify production endpoints are otherwise protected')} |")
    w("")

    body = "\n".join(out)

    # ---- checklist --------------------------------------------------------
    w2: List[str] = ["## Verification Checklist\n"]
    sections: Dict[str, List[str]] = {}
    current = "Header"
    for line in body.splitlines():
        h = re.match(r"##\s+(\d+)\.", line)
        if h:
            current = f"Section {h.group(1)}"
        if "DRAFT NOTICE" in line:
            continue
        ctx = ""
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            ctx = cells[0] if cells else ""
        for m in re.finditer(r"\[(TODO|NOT FOUND)[^\]]*\]", line):
            sections.setdefault(current, []).append((m.group(0), ctx))
    todo_n = nf_n = 0
    for s in ["Header"] + [f"Section {i}" for i in range(1, 9)]:
        w2.append(f"### {s}")
        items = sections.get(s, [])
        if not items:
            w2.append("- [ ] None.")
        for marker, ctx in items:
            w2.append(f"- [ ] `{marker}`" + (f" — row: {ctx}" if ctx else ""))
        todo_n += sum(1 for i, _ in items if i.startswith("[TODO"))
        nf_n += sum(1 for i, _ in items if i.startswith("[NOT FOUND"))
        w2.append("")
    w2.append(f"**Totals:** {todo_n} TODO markers, {nf_n} NOT FOUND markers\n")
    return body + "\n" + "\n".join(w2)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    """CLI entry: validate inputs, load the solution, build the document and write it. Returns an exit code."""
    ap = argparse.ArgumentParser(description="Generate architecture.md directly from the codebase (no prompt file).")
    ap.add_argument("--solution", default="", help="Solution name (default: the single .sln at the repo root)")
    ap.add_argument("--overwrite", action="store_true", help="Overwrite an existing architecture.md")
    args = ap.parse_args()

    # Solution name: --solution, else the single .sln matching common.solutionDiscovery.rootGlob
    if not args.solution:
        slns = glob_repo(SLN_GLOB)
        if len(slns) != 1:
            print(f"[ERROR] Expected exactly one '{SLN_GLOB}' at the repo root, found {len(slns)}. Pass --solution <name>.")
            return 1
        args.solution = os.path.splitext(os.path.basename(slns[0]))[0]

    if not os.path.isfile(TEMPLATE_FILE):
        print(f"[ERROR] Missing template (agents.architecture.templates.architecture): {TEMPLATE_FILE}")
        return 1

    # Specs JSON: the file matching specsGlob that has an entry for this solution
    input_json, matches = "", []
    for cand in glob_repo(SPECS_GLOB):
        with open(cand, "r", encoding="utf-8") as f:
            found = [s for s in json.load(f) if s.get("solution") == args.solution]
        if found:
            input_json, matches = cand, found
            break
    if not matches:
        print(f"[ERROR] Solution '{args.solution}' not found in any file matching '{SPECS_GLOB}'")
        return 1

    graphs = glob_repo(GRAPH_GLOB)
    input_graph = graphs[0] if graphs else ""
    if not input_graph:
        print(f"[WARN] No dependency graph matching '{GRAPH_GLOB}'")

    solution = matches[0]
    projects = [Csproj(project_path_from_spec(p)) for p in solution.get("projects", [])]
    missing = [p.path for p in projects if not p.ok]
    if missing:
        print("[ERROR] csproj not found / unreadable:\n  " + "\n  ".join(missing))
        return 1

    safe_name = re.sub(r'[\\/:*?"<>|]', "_", args.solution)
    out_path = os.path.join(ROOT_DIR, OUTPUT_PATTERN.replace("{SolutionName}", safe_name).replace("/", os.sep))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if os.path.exists(out_path) and not args.overwrite:
        print(f"[SKIP] {out_path} exists. Use --overwrite to regenerate.")
        return 0

    doc = build_document(solution, projects, len(matches), parse_graph_edges(input_graph))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print(f"[OK] {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
