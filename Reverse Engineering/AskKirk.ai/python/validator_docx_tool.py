"""DOCX helper for the Validator Agent (standard library + python-docx).

Subcommands
  read   <input.docx> [--out FILE] [--media-dir DIR]
         Print paragraphs ([Style|Level] text), tables (<TABLE>) and [IMAGE: file] markers; optionally save text and images.
  rules  <rules.json> [--template DOCX] [--out-dir DIR]
         Build a Golden Set Rules .docx for one endpoint and upsert docs/Golden_Set/endpoint-index.json.
  report <report.json> [--template DOCX] [--out-dir DIR]
         Build the Validation Report .docx (document control, executive summary, traceability matrix, findings,
         action plan) and a sibling .json (input plus severity, finding ids and computed summary).
Run from any directory; defaults resolve against the repository root (parent of python/).
  reset  [--phase 1|2|all]
         Empty docs/Golden_Set (1), docs/ValidatorDoc (2) or both, so a run starts without stale output.
"""
import argparse
import copy
import datetime
import json
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
GOLDEN_DIR = os.path.join(REPO_ROOT, 'docs', 'Golden_Set')
REPORT_DIR = os.path.join(REPO_ROOT, 'docs', 'Validation_Reports')
USE_CASE_REPORT_DIR = os.path.join(REPO_ROOT, 'docs', 'ValidatorDoc')
DEFAULT_TEMPLATE = os.path.join(REPO_ROOT, '.agents', 'skills', 'validator-agent', 'assets', 'Golden_Set_Template.docx')
INDEX_FILE = 'endpoint-index.json'

ST_COVERED, ST_PARTIAL, ST_MISSING, ST_CONFLICTING, ST_NOT_APPLICABLE, ST_TO_CONFIRM = (
    'Covered', 'Partially Covered', 'Missing', 'Conflicting', 'Not Applicable', 'To Confirm')
STATUSES = (ST_COVERED, ST_PARTIAL, ST_MISSING, ST_CONFLICTING, ST_NOT_APPLICABLE, ST_TO_CONFIRM)

# Severity is derived from the status only; the agent never assigns it.
SEVERITY = {'Conflicting': 'High', 'Missing': 'High', 'Partially Covered': 'Medium'}
SEVERITY_LEVELS = ['High', 'Medium']
DEPENDENCY_TYPES = ('Data store', 'External service', 'Configuration setting', 'Feature flag', 'Shared package')
DEFAULT_OWNER = 'To be assigned'
GAP_TYPES = ('Missing scenario', 'Missing validation', 'Missing error handling', 'Missing input or output detail',
             'Missing business rule or limit', 'Missing section', 'Inconsistent statement', 'Ambiguous wording', 'Other')
IMPROVEMENT_BASIS = ('Use case', 'Code', 'Both')
RE_SETTLED, RE_PARTLY, RE_NOT = ('Settled by RE_Details.md', 'Partly settled by RE_Details.md', 'Not settled by RE_Details.md')
RE_NA = 'Not looked up (no RE_Details.md)'
RE_STATUSES = (RE_SETTLED, RE_PARTLY, RE_NOT, RE_NA)
STATUS_DEFINITIONS = [
    ('Covered', 'The source states every Then statement of the rule or clearly requires the same behavior.'),
    ('Partially Covered', 'Some Then statements are addressed; others are absent or stated vaguely.'),
    ('Missing', 'The rule applies to the scope and the source says nothing about it.'),
    ('Conflicting', 'The source requires behavior that contradicts a Then statement.'),
    ('Not Applicable', 'The precondition of the rule cannot occur for this scope.'),
    ('To Confirm', 'The source or the code does not settle the point; it is not rated and is listed in the TODO list.'),
]
SEVERITY_DEFINITIONS = [
    ('High', 'Status Conflicting or Missing: expected behavior is contradicted or omitted.'),
    ('Medium', 'Status Partially Covered: expected behavior is stated incompletely.'),
    ('None', 'Status Covered, Not Applicable or To Confirm: no finding is raised (To Confirm goes to the TODO list).'),
]
REPORT_TYPES = {
    'user_story': ('User Story', 'User Story Validation Report'),
    'use_case': ('Use Case', 'Use Case Validation Report'),
}

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'


# ---------------------------------------------------------------- read
def _rels(z):
    out = {}
    if 'word/_rels/document.xml.rels' in z.namelist():
        for rel in ET.fromstring(z.read('word/_rels/document.xml.rels')).findall(REL + 'Relationship'):
            out[rel.get('Id')] = rel.get('Target')
    return out


def _para_text(p, rels):
    out = []
    for n in p.iter():
        if n.tag == W + 't':
            out.append(n.text or '')
        elif n.tag == W + 'tab':
            out.append('\t')
        elif n.tag == W + 'br':
            out.append('\n')
        elif n.tag == A + 'blip':
            target = rels.get(n.get(R + 'embed'), '')
            if target:
                out.append(f' [IMAGE: {os.path.basename(target)}] ')
    return ''.join(out)


def _para_prefix(p):
    ppr = p.find(W + 'pPr')
    style, level = '', ''
    if ppr is not None:
        ps = ppr.find(W + 'pStyle')
        if ps is not None:
            style = ps.get(W + 'val') or ''
        num = ppr.find(W + 'numPr')
        if num is not None:
            ilvl = num.find(W + 'ilvl')
            level = 'L' + (ilvl.get(W + 'val') if ilvl is not None else '0')
    return f'[{style}{"|" + level if level else ""}]'


def cmd_read(args):
    path = os.path.abspath(args.input)
    if not os.path.isfile(path):
        raise FileNotFoundError(f'Input document not found: {path}')
    lines = []
    with zipfile.ZipFile(path) as z:
        rels = _rels(z)
        root = ET.fromstring(z.read('word/document.xml'))
        if args.media_dir:
            os.makedirs(args.media_dir, exist_ok=True)
            for name in z.namelist():
                if name.startswith('word/media/') and not name.endswith('/'):
                    with open(os.path.join(args.media_dir, os.path.basename(name)), 'wb') as f:
                        f.write(z.read(name))
    for el in root.find(W + 'body'):
        if el.tag == W + 'p':
            text = _para_text(el, rels)
            if text.strip():
                lines.append(f'{_para_prefix(el)} {text}')
        elif el.tag == W + 'tbl':
            lines.append('<TABLE>')
            for tr in el.iter(W + 'tr'):
                cells = []
                for tc in tr.findall(W + 'tc'):
                    parts = [_para_text(p, rels) for p in tc.iter(W + 'p')]
                    cells.append(' / '.join(t for t in parts if t.strip()))
                lines.append(' | '.join(cells))
            lines.append('</TABLE>')
    text = '\n'.join(lines)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f'Content lines : {len(lines)}')
        print(f'Content file  : {os.path.abspath(args.out)}')
    else:
        sys.stdout.reconfigure(encoding='utf-8')
        print(text)


# ---------------------------------------------------------------- docx builder
def _load_docx_modules():
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import RGBColor
    return docx, WD_ALIGN_PARAGRAPH, qn, RGBColor


class DocBuilder:
    def __init__(self, template_path):
        if not os.path.isfile(template_path):
            raise FileNotFoundError(f'Template document not found: {template_path}')
        self.docx, self.align, self.qn, self.rgb = _load_docx_modules()
        self.doc = self.docx.Document(template_path)
        self.blue = self.rgb(0x1F, 0x4E, 0x79)
        self.grey = self.rgb(0x59, 0x59, 0x59)
        tbl = self.doc.tables[0] if self.doc.tables else None
        self.tbl_style = tbl.style if tbl is not None else 'Table Grid'
        self.hdr_shd = self._shd(tbl.rows[0].cells[0]) if tbl is not None else None
        self.body_shd = self._shd(tbl.rows[1].cells[0]) if tbl is not None and len(tbl.rows) > 1 else None
        # Keep sectPr so page setup and styles come from the template.
        body = self.doc.element.body
        for el in list(body):
            if not el.tag.endswith('sectPr'):
                body.remove(el)

    def _shd(self, cell):
        tcpr = cell._tc.tcPr
        shd = tcpr.find(self.qn('w:shd')) if tcpr is not None else None
        return copy.deepcopy(shd) if shd is not None else None

    def title(self, text):
        self.doc.add_paragraph(text, style='Title').alignment = self.align.CENTER

    def subtitle(self, text):
        p = self.doc.add_paragraph()
        p.alignment = self.align.CENTER
        r = p.add_run(text)
        r.bold = True
        r.font.color.rgb = self.grey

    def labeled(self, label, text):
        p = self.doc.add_paragraph()
        p.add_run(label).bold = True
        p.add_run(text)

    def para(self, text):
        self.doc.add_paragraph(text)

    def code(self, text):
        from docx.shared import Pt
        run = self.doc.add_paragraph().add_run(text)
        run.font.name = 'Consolas'
        run.font.size = Pt(8)

    def h1(self, text):
        self.doc.add_heading(text, level=1)

    def h2(self, text):
        self.doc.add_heading(text, level=2)

    def keyword(self, word):
        r = self.doc.add_paragraph().add_run(word)
        r.bold = True
        r.font.color.rgb = self.blue

    def bullets(self, items):
        for item in items:
            self.doc.add_paragraph(item, style='List Bullet 2')

    def table(self, headers, rows):
        t = self.doc.add_table(rows=len(rows) + 1, cols=len(headers))
        t.style = self.tbl_style
        for ri, row in enumerate([headers] + rows):
            for ci, val in enumerate(row):
                cell = t.cell(ri, ci)
                cell.text = ''
                run = cell.paragraphs[0].add_run(str(val))
                shd = self.hdr_shd if ri == 0 else self.body_shd
                if shd is not None:
                    cell._tc.get_or_add_tcPr().append(copy.deepcopy(shd))
                if ri == 0:
                    run.bold = True

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.doc.save(path)


def _slug(text):
    return re.sub(r'[^A-Za-z0-9]+', '-', text).strip('-')


def _require(obj, keys, where):
    for key in keys:
        if obj.get(key) in (None, '', []):
            raise ValueError(f"{where} is missing or has empty '{key}'")


# ---------------------------------------------------------------- rules
def _validate_rules(data):
    _require(data, ('title', 'subtitle', 'feature', 'intro', 'endpoint', 'source'), 'Rules JSON')
    _require(data, ('flow', 'business_rules', 'outcomes', 'cross_cutting', 'dependencies'), 'Rules JSON')
    _require(data['endpoint'], ('method', 'route', 'controller', 'action', 'keywords'), 'endpoint')
    for i, s in enumerate(data['flow'], 1):
        _require(s, ('layer', 'where', 'logic'), f'flow[{i}]')
    for i, r in enumerate(data['business_rules'], 1):
        _require(r, ('id', 'name', 'logic', 'source'), f'business_rules[{i}]')
    for i, o in enumerate(data['outcomes'], 1):
        _require(o, ('id', 'condition', 'status', 'response'), f'outcomes[{i}]')
    for i, c in enumerate(data['cross_cutting'], 1):
        _require(c, ('id', 'name', 'logic', 'source'), f'cross_cutting[{i}]')
    for i, d in enumerate(data['dependencies'], 1):
        _require(d, ('id', 'type', 'name', 'usage', 'source'), f'dependencies[{i}]')
        if d['type'] not in DEPENDENCY_TYPES:
            raise ValueError(f"dependencies[{i}] has invalid type '{d['type']}'; use one of {DEPENDENCY_TYPES}")
    for i, x in enumerate(data.get('external_facts', []), 1):
        _require(x, ('item', 'fact', 'source'), f'external_facts[{i}]')
    for sp in data.get('stored_procedures', []):
        _require(sp, ('name', 'purpose', 'parameters', 'logic', 'tables', 'returns'), f"stored_procedures '{sp.get('name', '?')}'")
        _procedure_sql(sp['name'])
    ids = _rule_ids(data)
    if len(ids) != len(set(ids)):
        raise ValueError('Ids must be unique across business_rules, outcomes, cross_cutting and dependencies')
    _check_source_files(data)


def _rule_ids(data):
    return [x['id'] for x in data['business_rules'] + data['outcomes'] + data['cross_cutting'] + data['dependencies']]


def _find_database_document():
    docs = os.path.join(REPO_ROOT, 'docs')
    for name in sorted(os.listdir(docs)):
        if name.endswith('Database-Document.md'):
            return os.path.join(docs, name)
    raise FileNotFoundError('Database document (docs/*Database-Document.md) not found')


def _procedure_sql(name):
    """Return the CREATE PROCEDURE text of a stored procedure, copied word for word from the database document."""
    path = _find_database_document()
    with open(path, 'r', encoding='utf-8-sig') as f:
        lines = f.read().split('\n')
    pattern = re.compile(r'\s*CREATE\s+PROCEDURE\s+\[dbo\]\.\[' + re.escape(name) + r'\]', re.I)
    start = next((i for i, line in enumerate(lines) if pattern.match(line)), None)
    if start is None:
        raise ValueError(f'Stored procedure {name} not found in {os.path.basename(path)}')
    end = next(i for i in range(start, len(lines)) if lines[i].strip().startswith('```'))
    return '\n'.join(line.rstrip() for line in lines[start:end]), os.path.basename(path)


def _check_source_files(data):
    """Every .cs file named in the flow, business rules, outcomes and cross-cutting rows must exist under src/."""
    known = set()
    for root, dirs, files in os.walk(os.path.join(REPO_ROOT, 'src')):
        dirs[:] = [d for d in dirs if d not in ('bin', 'obj')]
        known.update(files)
    texts = ([s['where'] for s in data['flow']] + [r['source'] for r in data['business_rules']] +
             [c['source'] for c in data['cross_cutting']] + [d['source'] for d in data['dependencies']] +
             [o.get('where', '') for o in data['outcomes']])
    missing = sorted({m for t in texts for m in re.findall(r'[A-Za-z0-9_]+\.cs\b', t) if m not in known})
    if missing:
        raise ValueError('Source file(s) named in the rules JSON were not found under src/: ' + ', '.join(missing))


def _upsert_index(out_dir, data, file_name):
    index_path = os.path.join(out_dir, INDEX_FILE)
    entries = []
    if os.path.isfile(index_path):
        with open(index_path, 'r', encoding='utf-8') as f:
            entries = json.load(f)
    ep = data['endpoint']
    key = f"{ep['method'].upper()} {ep['route']}".lower()
    entry = {
        'endpoint': f"{ep['method'].upper()} {ep['route']}",
        'method': ep['method'].upper(),
        'route': ep['route'],
        'controller': ep['controller'],
        'action': ep['action'],
        'keywords': ep['keywords'],
        'document': file_name,
        'rule_ids': _rule_ids(data),
        'generated_on': datetime.date.today().isoformat(),
    }
    entries = [e for e in entries if e['endpoint'].lower() != key] + [entry]
    entries.sort(key=lambda e: e['endpoint'].lower())
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2)
    return index_path, len(entries)


def _write_logic_sections(b, data):
    """End-to-end flow, business rules and calculations, outcome matrix and external package facts."""
    b.h1('End-to-End Business Flow')
    b.para('The steps in the order the code runs them, from the controller to the data store and back to the caller.')
    b.table(['Step', 'Layer', 'Where in the code', 'What happens'],
            [[str(i), s['layer'], s['where'], s['logic']] for i, s in enumerate(data['flow'], 1)])
    b.h1('Business Rules and Calculations')
    b.para('Every condition, default, limit and formula that decides the result, with where it is defined. '
           'Each row has an id (AC-xx) that a validation report refers to.')
    b.table(['Ref', 'Rule', 'Logic', 'Defined in'], [[r['id'], r['name'], r['logic'], r['source']] for r in data['business_rules']])
    b.h1('Outcome Matrix')
    b.para('What the caller receives for each condition, and what is logged.')
    b.table(['Ref', 'Condition', 'Status', 'Response', 'Logging and notes'],
            [[o['id'], o['condition'], str(o['status']), o['response'], o.get('notes', '-')] for o in data['outcomes']])
    _write_stored_procedures(b, data)
    b.h1('Cross-Cutting Behavior')
    b.para('Behavior that applies to every request, outside the business flow: authentication, required headers, '
           'rate limiting, CORS, security headers and routing. Each row has an id (AC-xx) that a validation report refers to.')
    b.table(['Ref', 'Behavior', 'Logic', 'Defined in'],
            [[c['id'], c['name'], c['logic'], c['source']] for c in data['cross_cutting']])
    b.h1('Dependencies')
    b.para('What this flow relies on outside its own business logic: the data store, external services, configuration '
           'settings, feature flags and shared packages. Each row has an id (AC-xx) that a validation report refers to.')
    b.table(['Ref', 'Type', 'Dependency', 'How the flow uses it', 'Defined in'],
            [[d['id'], d['type'], d['name'], d['usage'], d['source']] for d in data['dependencies']])
    if data.get('external_facts'):
        b.h1('Facts From External Packages')
        b.para('Behavior defined outside this solution, read from the compiled packages in the build output. '
               'Each row names the package and what was observed.')
        b.table(['Item', 'Fact', 'Source'], [[x['item'], x['fact'], x['source']] for x in data['external_facts']])


def _write_stored_procedures(b, data):
    """Database logic: description of each stored procedure plus its definition copied from the database document."""
    sps = data.get('stored_procedures')
    if not sps:
        return
    b.h1('Database Logic (Stored Procedures)')
    b.para('How the data store works for this endpoint. The definition under each procedure is copied word for word '
           'from the database document, which was not compared with the live database.')
    for sp in sps:
        b.h2(sp['name'])
        b.labeled('Purpose: ', sp['purpose'])
        b.keyword('Parameters')
        b.table(['Parameter', 'Type', 'Default', 'Meaning'],
                [[p['name'], p['type'], p.get('default', '-'), p['meaning']] for p in sp['parameters']])
        b.keyword('Logic')
        b.table(['Step', 'What it does'], [[str(i), t] for i, t in enumerate(sp['logic'], 1)])
        b.keyword('Tables read')
        b.table(['Table', 'Use'], [[t['table'], t['use']] for t in sp['tables']])
        b.keyword('Returns')
        b.bullets(sp['returns'])
        if sp.get('errors'):
            b.keyword('Errors and codes')
            b.table(['Code', 'Condition', 'Effect'], [[e['code'], e['condition'], e['effect']] for e in sp['errors']])
        sql, source = _procedure_sql(sp['name'])
        b.keyword(f'Definition (copied from {source})')
        b.code(sql)


def cmd_rules(args):
    path = os.path.abspath(args.rules_json)
    if not os.path.isfile(path):
        raise FileNotFoundError(f'Rules JSON not found: {path}')
    with open(path, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    _validate_rules(data)

    ep = data['endpoint']
    file_name = f"{ep['method'].upper()}_{_slug(ep['route'])}_Golden_Set_Rules.docx"
    out_dir = os.path.abspath(args.out_dir)
    b = DocBuilder(args.template)
    b.title(data['title'])
    b.subtitle(data['subtitle'])
    b.labeled('Feature: ', data['feature'])
    b.para(data['intro'])
    _write_logic_sections(b, data)
    ex = data.get('examples')
    if ex and ex.get('rows'):
        b.h1('Observed Examples')
        b.table(ex['headers'], ex['rows'])
    if data.get('summary'):
        b.h1('Summary')
        b.para(data['summary'])
    if data.get('open_items'):
        b.h1('Open Items for Confirmation')
        if data.get('open_items_intro'):
            b.para(data['open_items_intro'])
        b.bullets(data['open_items'])
    b.labeled('Source: ', data['source'])

    out_path = os.path.join(out_dir, file_name)
    b.save(out_path)
    index_path, count = _upsert_index(out_dir, data, file_name)
    print(f'Rules written : {len(_rule_ids(data))}')
    print(f'Output written to: {out_path}')
    print(f'Index updated : {index_path} ({count} endpoints)')


# ---------------------------------------------------------------- report
def _validate_report(data):
    _require(data, ('user_story', 'endpoints', 'results'), 'Report JSON')
    _require(data['user_story'], ('id', 'title', 'source'), 'user_story')
    for ep in data['endpoints']:
        _require(ep, ('endpoint', 'document', 'relevance'), 'endpoints[]')
    known = {e['endpoint'] for e in data['endpoints']}
    for r in data['results']:
        where = f"Result {r.get('rule_id', '?')}"
        _require(r, ('endpoint', 'rule_id', 'rule_name', 'status'), where)
        st = r['status']
        if st not in STATUSES:
            raise ValueError(f"{where} has invalid status '{st}'; use one of {STATUSES}")
        if r['endpoint'] not in known:
            raise ValueError(f"{where} references endpoint '{r['endpoint']}' not listed in endpoints[]")
        if st in SEVERITY:
            _require(r, ('evidence', 'gap', 'recommendation', 'suggested_text'), f"{where} ({st})")
            if not isinstance(r.get('recommendation_steps'), list) or not r['recommendation_steps']:
                raise ValueError(f"{where} ({st}) needs 'recommendation_steps': a non-empty list of concrete actions")
        elif st == ST_TO_CONFIRM:
            _require(r, ('gap', 'recommendation'), f"{where} ({st})")
            _validate_re_lookup(r, f"{where} ({st})")
        else:
            _require(r, ('evidence',), f"{where} ({st})")
        if st in (ST_COVERED, ST_PARTIAL, ST_CONFLICTING):
            _require(r, ('evidence_quote',), f"{where} ({st})")
    for u in data.get('unmapped_requirements', []):
        _require(u, ('requirement', 'note', 'recommendation', 'evidence_quote'), 'unmapped_requirements[]')
    for g in data.get('use_case_gaps', []):
        _require(g, ('use_case', 'section', 'gap_type', 'description', 'recommendation'), 'use_case_gaps[]')
        if g['gap_type'] not in GAP_TYPES:
            raise ValueError(f"use_case_gaps[] has invalid gap_type '{g['gap_type']}'; use one of {GAP_TYPES}")
    for i in data.get('improvements', []):
        _require(i, ('area', 'observation', 'suggestion', 'basis'), 'improvements[]')
        if i['basis'] not in IMPROVEMENT_BASIS:
            raise ValueError(f"improvements[] has invalid basis '{i['basis']}'; use one of {IMPROVEMENT_BASIS}")
    for t in data.get('todo_items', []):
        _require(t, ('item', 'reason', 'needed_from'), 'todo_items[]')
        _validate_re_lookup(t, f"todo_items[] '{t['item'][:40]}'")
    _check_quotes(data)


def _validate_re_lookup(item, where):
    """Every TODO item records what RE_Details.md says; a quote is checked verbatim against that file."""
    lk = item.get('re_lookup')
    if not isinstance(lk, dict):
        raise ValueError(f"{where} needs 're_lookup': look the point up in RE_Details.md and record the result")
    _require(lk, ('status', 'outcome'), f"{where} re_lookup")
    if lk['status'] not in RE_STATUSES:
        raise ValueError(f"{where} re_lookup has invalid status '{lk['status']}'; use one of {RE_STATUSES}")
    if lk['status'] == RE_NA:
        return
    _require(lk, ('source',), f"{where} re_lookup")
    if lk['status'] in (RE_SETTLED, RE_PARTLY):
        _require(lk, ('quote',), f"{where} re_lookup ({lk['status']})")
    else:
        _require(lk, ('searched',), f"{where} re_lookup ({lk['status']})")
    path = lk['source'] if os.path.isabs(lk['source']) else os.path.join(REPO_ROOT, lk['source'].replace('/', os.sep))
    if not os.path.isfile(path):
        raise ValueError(f"{where} re_lookup source not found: {lk['source']}")
    if lk.get('quote'):
        with open(path, 'r', encoding='utf-8-sig') as f:
            if _norm(lk['quote']) not in _norm(f.read()):
                raise ValueError(f"{where} re_lookup quote not found verbatim in {lk['source']}: {lk['quote'][:80]}")


def _norm(text):
    text = (text or '').replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', text).strip().lower()


def _check_quotes(data):
    """Every evidence_quote must appear verbatim in the evidence files listed in user_story.source (when readable)."""
    corpus = ''
    for part in str(data['user_story']['source']).split(';'):
        part = part.strip()
        if part.lower().endswith(('.txt', '.md')):
            path = part if os.path.isabs(part) else os.path.join(REPO_ROOT, part.replace('/', os.sep))
            if os.path.isfile(path):
                with open(path, 'r', encoding='utf-8-sig') as f:
                    corpus += ' ' + f.read()
    if not corpus.strip():
        return
    haystack = _norm(corpus)
    quoted = (data['results'] + data.get('unmapped_requirements', []) +
              data.get('use_case_gaps', []) + data.get('improvements', []))
    bad = []
    for item in quoted:
        q = item.get('evidence_quote')
        for text in ([q] if isinstance(q, str) else (q or [])):
            if text and _norm(text) not in haystack:
                bad.append(f"{item.get('rule_id') or item.get('requirement') or item.get('area') or item.get('section')}: {text[:80]}")
    if bad:
        raise ValueError('evidence_quote not found verbatim in the evidence files; quote exactly or move the item to '
                         'the TODO list:\n  ' + '\n  '.join(bad))


def _assign_findings(data):
    """Set severity on every non-covered result and number findings High first, then by rule order."""
    rank = {lvl: i for i, lvl in enumerate(SEVERITY_LEVELS)}
    flagged = []
    for r in data['results']:
        sev = SEVERITY.get(r['status'])
        if sev:
            r['severity'] = sev
            flagged.append(r)
    flagged.sort(key=lambda r: (rank[r['severity']], r['endpoint'], r['rule_id']))
    for i, r in enumerate(flagged, 1):
        r['finding_id'] = f'F-{i:02d}'
    for prefix, key in (('G', 'use_case_gaps'), ('I', 'improvements'), ('U', 'unmapped_requirements')):
        for i, item in enumerate(data.get(key, []), 1):
            item['ref'] = f'{prefix}-{i:02d}'
    data['todo'] = _todo_list(data)
    return flagged


def _todo_list(data):
    """TODO list = results rated 'To Confirm' plus todo_items the agent could not settle from the evidence."""
    todo = []
    for r in data['results']:
        if r['status'] == ST_TO_CONFIRM:
            todo.append({'item': f"{r['rule_id']} {r['rule_name']} ({r['endpoint']})", 'reason': r['gap'],
                         'needed_from': r['recommendation'], 're_lookup': r['re_lookup']})
    todo += [{'item': t['item'], 'reason': t['reason'], 'needed_from': t['needed_from'], 're_lookup': t['re_lookup']}
             for t in data.get('todo_items', [])]
    for i, t in enumerate(todo, 1):
        t['ref'] = f'T-{i:02d}'
    return todo


def _summarize(data):
    counts = {s: 0 for s in STATUSES}
    by_endpoint = {}
    severity_counts = {lvl: 0 for lvl in SEVERITY_LEVELS}
    for r in data['results']:
        counts[r['status']] += 1
        by_endpoint.setdefault(r['endpoint'], {s: 0 for s in STATUSES})[r['status']] += 1
        if r.get('severity'):
            severity_counts[r['severity']] += 1
    return {
        'total_rules_evaluated': len(data['results']),
        'applicable_rules': len(data['results']) - counts[ST_NOT_APPLICABLE],
        'status_counts': counts,
        'by_endpoint': by_endpoint,
        'finding_count': sum(severity_counts.values()),
        'severity_counts': severity_counts,
        'unmapped_requirement_count': len(data.get('unmapped_requirements', [])),
        'use_case_gap_count': len(data.get('use_case_gaps', [])),
        'improvement_count': len(data.get('improvements', [])),
        'todo_count': len(data['todo']),
        'todo_settled_count': sum(1 for t in data['todo'] if t['re_lookup']['status'] == RE_SETTLED),
        'todo_partly_settled_count': sum(1 for t in data['todo'] if t['re_lookup']['status'] == RE_PARTLY),
    }


def _golden_generated_on(document):
    path = os.path.join(GOLDEN_DIR, INDEX_FILE)
    if os.path.isfile(path):
        with open(path, 'r', encoding='utf-8') as f:
            for e in json.load(f):
                if e.get('document') == document:
                    return e.get('generated_on', '')
    return ''


def _uc_ids(text):
    return ', '.join(sorted(set(re.findall(r'UC-\d+', text or ''))))


def _steps(items):
    return '\n'.join(f'{i}. {t}' for i, t in enumerate(items, 1))


def _write_report(b, data, flagged):
    story = data['user_story']
    kind, title = REPORT_TYPES.get(data.get('report_type', 'user_story'), REPORT_TYPES['user_story'])
    is_uc = data.get('report_type') == 'use_case'
    dc = data.get('document_control', {})
    s = data['summary']
    c = s['status_counts']
    todo = data['todo']
    endpoints = ', '.join(e['endpoint'] for e in data['endpoints'])
    baselines = '; '.join(
        f"{e['document']} (generated {_golden_generated_on(e['document']) or 'date not available'})"
        for e in data['endpoints'])

    b.title(title)
    b.subtitle(f"{endpoints}")

    b.h1('1. Document Control')
    b.table(['Item', 'Detail'], [
        ['Report ID', f"{_slug(str(story['id']))}_Validation_Report"],
        ['Report type', f'{kind} validation against Golden Set rules'],
        ['Subject', f"{story['id']} - {story['title']}"],
        ['Endpoint(s)', endpoints],
        ['Baseline (Golden Set)', baselines],
        [f'{kind} evidence', story['source']],
        ['Generated', data['generated_on']],
        ['Version', dc.get('version', '1.0')],
        ['Status', dc.get('status', 'Draft')],
        ['Prepared by', dc.get('prepared_by', 'Validator Agent')],
        ['Reviewed by', dc.get('reviewed_by', 'Pending')],
    ])

    b.h1('2. Executive Summary')
    sev_text = ', '.join(f"{s['severity_counts'][lvl]} {lvl}" for lvl in SEVERITY_LEVELS)
    b.para(f"{s['total_rules_evaluated']} Golden Set rules were evaluated: {c[ST_COVERED]} fully covered, "
           f"{c[ST_PARTIAL]} partially covered, {c[ST_MISSING]} missing, {c[ST_CONFLICTING]} conflicting, "
           f"{c[ST_NOT_APPLICABLE]} not applicable, {c[ST_TO_CONFIRM]} to confirm. "
           f"This raised {s['finding_count']} findings ({sev_text}). "
           f"The review also found {s['use_case_gap_count']} missed items within the {kind.lower()}, "
           f"{s['unmapped_requirement_count']} statements without a Golden Set rule, "
           f"{s['improvement_count']} improvement opportunities and {s['todo_count']} TODO items "
           f"({s['todo_settled_count']} settled and {s['todo_partly_settled_count']} partly settled by RE_Details.md).")
    b.table(['Measure', 'Count'],
            [[st, str(c[st])] for st in STATUSES] +
            [[f'Findings - {lvl}', str(s['severity_counts'][lvl])] for lvl in SEVERITY_LEVELS] +
            [[f'{kind} content without a Golden Set rule', str(s['unmapped_requirement_count'])],
             [f'Missed items within the {kind.lower()}', str(s['use_case_gap_count'])],
             ['Improvement opportunities', str(s['improvement_count'])],
             ['TODO items', str(s['todo_count'])]])
    top = SEVERITY_LEVELS[0]
    high = [r for r in flagged if r['severity'] == top]
    if high:
        b.para(f'{top} severity findings:')
        b.bullets([f"{r['finding_id']} {r['rule_id']} {r['rule_name']}: {r.get('gap') or r.get('recommendation')}" for r in high])
    if data.get('overall_assessment'):
        b.para(data['overall_assessment'])

    b.h1('3. Scope and Method')
    b.para(data.get('purpose') or f'The {kind.lower()} evidence is compared with the Golden Set rules of the listed endpoints.')
    b.para('Golden Set rules are derived from the source code only. Rules marked (Confirm) in the Golden Set rest on facts '
           'the code does not settle. Each rule is rated against the evidence text only; unstated behavior is not credited. '
           'Every rating that credits the evidence carries a verbatim quote that the tool checked against the evidence file. '
           'Where the evidence or the code does not settle a point, the point is not guessed: it is rated To Confirm and '
           'listed in the TODO list. Severity is derived from the status and is not a score.')
    b.para('Checks made: (a) business logic in the code that the evidence does not capture; (b) evidence that states '
           'behavior with no Golden Set rule behind it; (c) behavior where the evidence and the Golden Set differ; '
           f'(d) items missing or inconsistent inside the {kind.lower()} itself; (e) improvement opportunities.')
    b.h2('Status definitions')
    b.table(['Status', 'Meaning'], [list(x) for x in STATUS_DEFINITIONS])
    b.h2('Severity definitions')
    b.table(['Severity', 'Meaning'], [list(x) for x in SEVERITY_DEFINITIONS])

    b.h1('4. Traceability Matrix')
    for e in data['endpoints']:
        rs = [r for r in data['results'] if r['endpoint'] == e['endpoint']]
        b.h2(e['endpoint'])
        b.para(f"Golden Set document: {e['document']}. Why relevant: {e['relevance']}")
        head = ['Rule', 'Rule Name'] + (['Use Cases Cited'] if is_uc else []) + ['Status', 'Severity', 'Finding']
        rows = []
        for r in rs:
            row = [r['rule_id'], r['rule_name']] + ([_uc_ids(r.get('evidence')) or '-'] if is_uc else [])
            rows.append(row + [r['status'], r.get('severity', '-'), r.get('finding_id', '-')])
        b.table(head, rows)

    b.h1('5. Findings')
    if flagged:
        for r in flagged:
            rows = []
            if r.get('expected'):
                rows.append(['Golden Set expectation', r['expected']])
            rows += [['Evidence', r['evidence']],
                     ['Verbatim quote', r.get('evidence_quote') or '-'],
                     ['Gap', r['gap']]]
            if r.get('impact'):
                rows.append(['Impact', r['impact']])
            rows += [['Recommendation', r['recommendation']],
                     ['Recommended actions', _steps(r['recommendation_steps'])],
                     ['Suggested wording', r['suggested_text']]]
            b.table([f"{r['finding_id']} | {r['rule_id']} {r['rule_name']}",
                     f"{r['status']} | Severity {r['severity']} | {r['endpoint']}"], rows)
            b.para('')
    else:
        b.para('No findings. Every applicable rule is fully covered.')

    b.h1('6. Rules Without Findings')
    clean = [r for r in data['results'] if not r.get('severity') and r['status'] != ST_TO_CONFIRM]
    if clean:
        b.table(['Rule', 'Rule Name', 'Status', 'Evidence'],
                [[r['rule_id'], r['rule_name'], r['status'], r.get('evidence', '')] for r in clean])
    else:
        b.para('None.')

    b.h1(f'7. {kind} Content Without a Golden Set Rule')
    b.para('Behavior the evidence states that no Golden Set rule (so no code) supports. Confirm each item against the code '
           'before keeping it.')
    unmapped = data.get('unmapped_requirements', [])
    if unmapped:
        b.table(['Ref', 'Content', 'Verbatim quote', 'Note', 'Recommendation'],
                [[u['ref'], u['requirement'], u['evidence_quote'], u['note'], u['recommendation']] for u in unmapped])
    else:
        b.para('None. Every statement in the evidence maps to at least one Golden Set rule.')

    b.h1(f'8. Missed Items Within the {kind}')
    b.para(f'Items missing or inconsistent inside the {kind.lower()} itself, regardless of the Golden Set.')
    gaps = data.get('use_case_gaps', [])
    if gaps:
        b.table(['Ref', 'Location', 'Type', 'Description', 'Recommendation'],
                [[g['ref'], f"{g['use_case']}, {g['section']}", g['gap_type'], g['description'], g['recommendation']]
                 for g in gaps])
    else:
        b.para('None found.')

    b.h1('9. Business Logic Improvement Opportunities')
    imps = data.get('improvements', [])
    if imps:
        b.table(['Ref', 'Area', 'Observation', 'Suggested improvement', 'Basis'],
                [[i['ref'], i['area'], i['observation'], i['suggestion'], i['basis']] for i in imps])
    else:
        b.para('None identified.')

    b.h1('10. TODO List (Not Settled by the Evidence)')
    b.para('Points the agent could not settle from the evidence or the code. They are not rated and not guessed. '
           'Each point was looked up in RE_Details.md of the same use case: a point it settles is marked '
           '"Settled by RE_Details.md" with a verbatim quote; the rating of the rule is not changed by the lookup, and the '
           'settled fact still needs a person to confirm it and to update the use case.')
    if todo:
        rows = []
        for t in todo:
            lk = t['re_lookup']
            detail = [lk['status'], lk['outcome']]
            if lk.get('quote'):
                detail.append('Quote: "' + lk['quote'] + '"')
            if lk.get('searched'):
                detail.append('Searched: ' + lk['searched'])
            if lk.get('source'):
                detail.append('Source: ' + lk['source'])
            rows.append([t['ref'], t['item'], t['reason'], t['needed_from'], '\n'.join(detail)])
        b.table(['Ref', 'Item', 'Why it is not settled', 'Needed from / what to confirm', 'RE_Details.md lookup'], rows)
    else:
        b.para('None.')

    b.h1('11. Action Plan')
    plan = []
    for r in flagged:
        plan.append([r['finding_id'], 'Finding', _steps(r['recommendation_steps']), r['severity'], DEFAULT_OWNER])
    for g in gaps:
        plan.append([g['ref'], 'Missed item', g['recommendation'], '-', DEFAULT_OWNER])
    for u in unmapped:
        plan.append([u['ref'], 'No Golden Set rule', u['recommendation'], '-', DEFAULT_OWNER])
    for i in imps:
        plan.append([i['ref'], 'Improvement', i['suggestion'], '-', DEFAULT_OWNER])
    for t in todo:
        lk = t['re_lookup']
        action = (f"Confirm and record: {lk['outcome']}" if lk['status'] != RE_NOT else t['needed_from'])
        plan.append([t['ref'], 'TODO', action, '-', DEFAULT_OWNER])
    if plan:
        b.table(['Ref', 'Source', 'Action', 'Severity', 'Owner'], plan)
    else:
        b.para('No action required.')

    b.h1('12. Open Items and Limitations')
    items = list(data.get('open_items', []))
    items.append('Golden Set rules marked (Confirm) are not verified by code; findings that depend on them need confirmation.')
    items.append('Behavior of external packages is not visible to the analysis and is outside this report.')
    b.bullets(items)

    b.h1('Appendix A. Source Documents')
    b.bullets([x.strip() for x in story['source'].split(';') if x.strip()] +
              [e['document'] for e in data['endpoints']])
    b.h1('Appendix B. Revision History')
    b.table(['Version', 'Date', 'Author', 'Change'],
            [[dc.get('version', '1.0'), data['generated_on'], dc.get('prepared_by', 'Validator Agent'), 'Initial report']])


def cmd_report(args):
    path = os.path.abspath(args.report_json)
    if not os.path.isfile(path):
        raise FileNotFoundError(f'Report JSON not found: {path}')
    with open(path, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    _validate_report(data)
    data['generated_on'] = datetime.date.today().isoformat()
    flagged = _assign_findings(data)
    data['summary'] = _summarize(data)

    story = data['user_story']
    base = f"{_slug(str(story['id']))}_Validation_Report"
    out_dir = os.path.abspath(args.out_dir)
    b = DocBuilder(args.template)
    s = data['summary']
    _write_report(b, data, flagged)

    docx_path = os.path.join(out_dir, base + '.docx')
    json_path = os.path.join(out_dir, base + '.json')
    b.save(docx_path)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print(f"Rules evaluated: {s['total_rules_evaluated']}")
    print(f"Status counts  : {json.dumps(s['status_counts'])}")
    print(f"Findings       : {s['finding_count']} {json.dumps(s['severity_counts'])}")
    print(f"Other checks   : {s['use_case_gap_count']} missed items, {s['unmapped_requirement_count']} without a rule, "
          f"{s['improvement_count']} improvements, {s['todo_count']} TODO "
          f"({s['todo_settled_count']} settled and {s['todo_partly_settled_count']} partly settled by RE_Details.md)")
    print(f'Report written to: {docx_path}')
    print(f'Scoring input    : {json_path}')


# ---------------------------------------------------------------- reset
def cmd_reset(args):
    """Empty the generated output folders so a run starts fresh and no stale endpoint, rule or report survives."""
    targets = {'1': [GOLDEN_DIR], '2': [USE_CASE_REPORT_DIR], 'all': [GOLDEN_DIR, USE_CASE_REPORT_DIR]}[args.phase]
    docs_root = os.path.join(REPO_ROOT, 'docs')
    locked = []
    for folder in targets:
        if os.path.dirname(os.path.abspath(folder)) != docs_root:
            raise ValueError(f'Refusing to clear a folder outside {docs_root}: {folder}')
        os.makedirs(folder, exist_ok=True)
        removed = 0
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
                removed += 1
            except OSError as exc:
                locked.append(f'{path} ({exc.strerror})')
        print(f'Cleared  : {folder} ({removed} item(s) removed)')
    if locked:
        print('Could not remove (close the file in the program that has it open and run reset again):')
        for item in locked:
            print('  ' + item)
        raise SystemExit(1)
    print('Reset complete')


# ---------------------------------------------------------------- main
def main():
    parser = argparse.ArgumentParser(description='DOCX helper for the Validator Agent.')
    sub = parser.add_subparsers(dest='command', required=True)

    p = sub.add_parser('read')
    p.add_argument('input')
    p.add_argument('--out')
    p.add_argument('--media-dir')
    p.set_defaults(func=cmd_read)

    p = sub.add_parser('rules')
    p.add_argument('rules_json')
    p.add_argument('--template', default=DEFAULT_TEMPLATE)
    p.add_argument('--out-dir', default=GOLDEN_DIR)
    p.set_defaults(func=cmd_rules)

    p = sub.add_parser('report')
    p.add_argument('report_json')
    p.add_argument('--template', default=DEFAULT_TEMPLATE)
    p.add_argument('--out-dir', default=REPORT_DIR)
    p.set_defaults(func=cmd_report)

    p = sub.add_parser('reset', help='Empty docs/Golden_Set (phase 1), docs/ValidatorDoc (phase 2) or both')
    p.add_argument('--phase', choices=['1', '2', 'all'], default='all')
    p.set_defaults(func=cmd_reset)

    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
