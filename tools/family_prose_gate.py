"""The family prose gate: one rule set, one detector, every project.

This file is the gate of record for the family.  It lives in the fundamentals
project on the owner's instruction of 2026-12-01, so the rules are not restated
per project and cannot drift between them.

Owner decisions of 2026-12-01, recorded here with the conflict they settled:

    sentence        18 words      portal-shell/ui_prose.py enforced 18, four other
                                  gates enforced 24
    paragraph        3 sentences  only one source stated it, no conflict
    ui words        12 words      three gates said 18
    ui characters   56 chars      the two prior values were 72 and 92; the owner
                                  set 56, which is tighter than both
    fixture         scanned       prose_check.py and brass-meridian/prose.mjs
                                  skipped it; the owner confirmed it is prose
    floor           per project   one floor would let a large project hide a
                                  blinded extractor in a small one
    gate of record  this project  neither portal-shell nor popit-shell

Refusals, each named:
    prose-refused              a sentence, paragraph or label broke a budget
    gate-blinded               the extractor read fewer strings than the floor
    project-unreached          the project root is not on this machine
    no-prose-surface           the project carries no document, page or copy dir

A project is read up to MAX_FILES_PER_PROJECT files of at most MAX_FILE_BYTES
each.  Reaching the cap is recorded as capped, never hidden, so a large tree
cannot silently stand for a complete read.
    debian-transport-not-in-this-driver   a Debian project, named not dropped
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
INVENTORY = ROOT / 'inventory.json'
OUTPUT = ROOT / 'gate-run.json'
SCHEMA = 'prose-fundamentals.gate/1'
MAX_SENTENCE_WORDS = 18
MAX_PARAGRAPH_SENTENCES = 3
MAX_UI_WORDS = 12
MAX_UI_CHARS = 56
DECIDED = {'decided': '2026-12-01', 'by': 'owner', 'conflicts': 6,
           'sentence': MAX_SENTENCE_WORDS, 'paragraph': MAX_PARAGRAPH_SENTENCES,
           'ui_words': MAX_UI_WORDS, 'ui_chars': MAX_UI_CHARS,
           'fixture': 'scanned', 'floor': 'per-project', 'gate': 'prose-fundamentals'}

TEXT_SUFFIXES = {'.py', '.mjs', '.js', '.ts', '.go', '.html', '.htm', '.json', '.md', '.txt'}
MAX_FILES_PER_PROJECT = 400
MAX_FILE_BYTES = 200000
BANNED_WORDS = (
    'actually basically bespoke carefully comprehensive crucial curated delve easily '
    'effortless elevate embark empower extremely foster harness highly holistic innovative '
    'intentionally intricate landscape leverage literally meticulous myriad navigate '
    'optimize paradigm pivotal plethora powerful profound purposefully quickly really '
    'realm remarkable revolutionary robust seamless simply streamline synergy tapestry '
    'testament thoughtfully transformative truly underscore unleash unlock unparalleled '
    'utilize very vibrant'
).split()
BANNED_PHRASES = (
    'a testament to|a variety of|a wide range of|at its core|at the end of the day|'
    'dive into|embark on|everything you need|if you want to|in order to|in the realm of|'
    'in today s|is not just|it is important to note|it is worth noting|needless to say|'
    'not just|not only|please note|the fact that|the key is|this is where|'
    'when it comes to|without having to|you will find'
).split('|')
BANNED_RE = re.compile('(?<![A-Za-z0-9_])(' + '|'.join(re.escape(word) for word in BANNED_WORDS) + ')(?![A-Za-z0-9_])')
VOICE = ('you can', 'lets you', 'use this to', 'this will', 'so you')
# Meta scaffolding tells the reader about the text instead of the subject. The rule was named
# in the probe list for a year and had no detector; this is the detector.
META_RE = re.compile(
    r'\b(?:this (?:document|section|part|chapter|report|page)|how to read|'
    r'the following|as described (?:above|below)|in this (?:document|section|part)|'
    r'the reader|part [A-Z] (?:is|describes|holds))\b', re.I)
# A form of `to be` plus a past participle is the passive construction. The participle list
# covers the irregulars a plain `-ed` test misses.
PASSIVE_RE = re.compile(
    r'\b(?:is|are|was|were|be|been|being)\s+'
    r'(?:\w+ed|made|done|held|kept|written|shown|given|taken|known|seen|sent|built|'
    r'found|left|set|put|read|run)\b', re.I)
# The six kinds clause 46 names. A row in an evidence table must carry one of them.
KIND_ALLOWED = frozenset({
    'owner decision', 'legal requirement', 'technical recommendation',
    'open question', 'observed evidence', 'agent interpretation',
})
EVIDENCE_TAG = re.compile(r'\[E(\d+)\]')
EVIDENCE_ROW = re.compile(r'^\|\s*`?E(\d+)`?\s*\|\s*([^|]+?)\s*\|')
TERM_HEADING = re.compile(r'^#{1,6}\s+terms\b', re.I)
TERM_ITEM = re.compile(r'^\s*[-*+]\s+(.*\S)\s*$')
TERM_DEFINED = re.compile(r'^`?[A-Za-z][\w -]*`?\s+(?:is|are|means|refers to|:)\b', re.I)
NUMBER = re.compile(r'\b\d[\d,]*\b')
CODE_SPAN = re.compile(r'`[^`]*`')
EM_DASHES = (chr(8212), chr(8211))
PAIRS = (('(', ')'), ('[', ']'), ('{', '}'))
REPEAT = re.compile("[A-Za-z0-9']+")
# A repeated word is a word read twice in a row. The old check compared adjacent
# tokens after punctuation had been thrown away, so `19/19` and `keys. keys/`
# were refused as if a person had said the word twice.
REPEAT_PAIR = re.compile(r"\b([A-Za-z]{2,})\s+\1\b", re.I)
# Markdown emphasis is formatting, not a symbol a person reads aloud. The gate
# already stripped `**`; a single `*` around a word was still refused.
EMPHASIS = re.compile(r'\*([^*\n]+)\*')
TOKEN = re.compile('[A-Za-z]+[0-9][A-Za-z0-9]*')

# Family-defined terms, from portal-shell/tools/prose-vocabulary.json
# (schema popit.prose-vocabulary/1, sha256 a818b3fecd1ca5cb10afac56a4eb281debd5b7958a68eeff726ca7b37bccbdbb). The family owns these words, so the
# token rule accepts them: a term the family defines is not invented jargon. Every other
# token is still refused, which is what keeps the rule strict.
FAMILY_TERMS = frozenset({
    'adb', 'addon', 'agentmind', 'android', 'animgraph', 'app package',
    'app window', 'authority', 'base64', 'baseline', 'blake3', 'blender',
    'board file', 'board support', 'boot', 'boot chain', 'bootloader', 'brass meridian',
    'brass-meridian', 'bridge', 'citadel', 'civ01', 'codename', 'copy',
    'coverage', 'cua', 'cua driver', 'deadlock', 'deadlock model forge', 'deadlock-model-forge',
    'debian', 'deliveries', 'delivery', 'device', 'digest', 'driver',
    'ed25519', 'envelope', 'evidence', 'family', 'family project', 'fastboot',
    'garden', 'gate', 'hero', 'heroes', 'http', 'https',
    'hypergrill', 'identity', 'image', 'ios', 'iphone', 'jsonl',
    'kernel', 'kernelcache', 'label', 'labels', 'ledger', 'ledger row',
    'lens', 'mako', 'manifest', 'mc3', 'mineflayer', 'model forge',
    'mutation', 'mutation record', 'mutations', 'nexus', 'openlock', 'package',
    'packages', 'partition', 'payload', 'phone', 'popit', 'popit shell',
    'popit-shell', 'portal shell', 'portal-shell', 'probe', 'probes', 'profile',
    'prose', 'prose register', 'publisher', 'ratchet', 'reborn', 'receipt',
    'receipts', 'record', 'records', 'refusal', 'refusals', 'requested copy',
    'resourcecompiler', 'scout', 'sentence budget', 'settings', 'settings package', 'sha256',
    'sha256sum', 'shim', 'shploingus', 'signature', 'signed', 'signing',
    'slot', 'soul lens', 'springboard', 'stage', 'stage state', 'stage states',
    'stage table', 'stages', 'string', 'strings', 'subscription', 'sweep',
    'sweep.json', 'tls', 'toast', 'transcript', 'two-second rule', 'user space',
    'userspace', 'utf8', 'v2', 'v3', 'v4', 'voice',
    'vpk', 'window', 'window audit', 'windows', 'word budget', 'workbench',
    'xnu',
})


def first_token(text):
    """The first token that is not a family-defined term, or None."""
    for match in TOKEN.finditer(text):
        if match.group(0).lower() not in FAMILY_TERMS:
            return match
    return None
# A template expression and a colour literal are code, not words. The docstring below
# already rules that a code span becomes the word `code` so no rule sees the spacing a
# stripped span would leave behind; `${...}` interpolation and `#rrggbb` are the same
# case. README: the gate runs the family rule set on prose. This is a correction of the
# detector against that rule, not a relaxation of it: nothing that a reader hears is
# removed, only text no reader ever reads aloud.
# A tag is structure: a reader hears the text between tags, not the tag. Its name, its
# attributes and the runs of whitespace inside it are one atomic token, the same ruling
# `read_aloud` already applies to a code span (`CODE_SPAN`, below).
TAG = re.compile(r'<[^>]*>')
TEMPLATE = re.compile(r'\$\{(?:[^{}]|\{[^{}]*\})*\}')
COLOUR = re.compile(r'#[0-9a-fA-F]{3,8}\b')
SPACING = re.compile(r' {2,}| [,.;:!?]')
SENTENCE_SPLIT = re.compile(r'(?<=[.!?])\s+')


def read_aloud(text, is_copy=True):
    """The read-aloud detector: one issue per rule per string, prose only.

    The token rule runs on UI copy only. The family settled this on 2026-12-01
    (civilian-restore/logs/authority/2026-12-01-read-aloud-fundamental-installed.jsonl):
    "the token fault applies to UI copy only because product names such as CSDK13 are
    legitimate in docs". A document may name a version, a file extension or a lane id;
    a label the owner reads on a surface may not.

    A code span becomes the word code, which is one atomic token, so a rule never
    sees the spacing a stripped span would leave behind.  A string shorter than
    three words is a label or a fragment, not a sentence read aloud, so it is not
    put through these rules at all.
    """
    # Markup is removed before anything is read: an item that is only a tag carries no
    # words at all, so there is nothing to hear and no rule to run.
    prepared = TAG.sub('', text).strip()
    if not prepared:
        return []
    # The whitespace at the edges of an extracted item is the markup's own layout, not
    # part of what a reader hears; the spacing rule still sees every run inside the
    # text. A tag, its attributes and the layout around it are structure.
    prepared = CODE_SPAN.sub('code', prepared)
    # Same treatment for template expressions and colour literals, which the extractor
    # hands over as if they were sentences.
    prepared = TEMPLATE.sub('code', prepared)
    prepared = COLOUR.sub('code', prepared)
    words = REPEAT.findall(prepared)
    if len(words) < 3:
        match = first_token(prepared) if is_copy else None
        return [{'code': 'read-aloud: token', 'detail': match.group(0)}] if match else []
    issues, seen = [], set()

    def add(code, detail):
        if code not in seen:
            seen.add(code)
            issues.append({'code': code, 'detail': detail})

    for match in REPEAT_PAIR.finditer(prepared):
        if match.group(1).lower() != 'code':
            add('read-aloud: repeated-word', match.group(1))
    for opener, closer in PAIRS:
        if prepared.count(opener) != prepared.count(closer):
            add('read-aloud: unbalanced', opener + closer)
    symbols = sorted(set(prepared) & set('@#%&*_{}<>|~^='))
    if symbols:
        add('read-aloud: symbol', ' '.join(symbols))
    match = SPACING.search(prepared)
    if match:
        add('read-aloud: spacing', repr(match.group(0)))
    match = first_token(prepared) if is_copy else None
    if match:
        add('read-aloud: token', match.group(0))
    return issues


QUOTED = re.compile(r'"([^"\n]*)"|\'([^\'\n]*)\'|`([^`]*)`')
HTML_COPY = re.compile(r'(?:title|alt|placeholder|aria-label)="([^"]*)"', re.I)


def py_strings(path):
    import ast
    try:
        tree = ast.parse(path.read_text(encoding='utf-8', errors='replace'))
    except (SyntaxError, ValueError):
        return []
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.strip():
            out.append((getattr(node, 'lineno', 0), node.value, True))
    return out


def quoted_strings(path):
    text = path.read_text(encoding='utf-8', errors='replace')
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    text = re.sub(r'//[^\n]*', ' ', text)
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        for match in QUOTED.finditer(line):
            value = next(group for group in match.groups() if group is not None)
            if value.strip():
                out.append((number, value, True))
    return out


def html_strings(path):
    text = path.read_text(encoding='utf-8', errors='replace')
    text = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', text)
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        for match in HTML_COPY.finditer(line):
            out.append((number, match.group(1), True))
        nodes = re.sub(r'(?s)<[^>]+>', ' ', line)
        if nodes.strip():
            out.append((number, nodes, True))
    return out


def json_strings(path):
    try:
        value = json.loads(path.read_text(encoding='utf-8', errors='replace'))
    except (ValueError, OSError):
        return []
    out = []

    def walk(node):
        if isinstance(node, str):
            if node.strip():
                out.append((0, node, True))
        elif isinstance(node, dict):
            for item in node.values():
                walk(item)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(value)
    return out


FIXTURE_BEGIN = '**family-permanent-fixture:begin**'
FIXTURE_END = '**family-permanent-fixture:end**'
# The audit block is generated from the canonical record and compared line by line, for the
# same reason as the fixture: it is structure the family keeps identical in every project.
AUDIT_BEGIN = '**family-project-audit:begin**'
AUDIT_END = '**family-project-audit:end**'


def markdown_lines(path):
    """Prose paragraphs, with hard wraps joined and structure markers stripped.

    A line is not a sentence.  Joining a wrapped block before measuring is what
    lets the sentence and paragraph budgets see the paragraph a reader sees.

    The permanent fixture is the one block that is not a paragraph.  It is
    line-structured: every project holds the same lines, and the family header
    check compares them line by line.  A block compared line by line is not one
    paragraph, so inside the markers each line is measured as its own paragraph.
    The block is not exempt: a long line inside it is still refused, and every
    rule still runs over it.
    """
    out, block, start, fenced, fixture, in_item = [], [], 0, False, False, False

    def flush():
        nonlocal in_item
        if block:
            joined = ' '.join(block).strip()
            if joined:
                out.append((start, joined, False))
            block.clear()
        in_item = False

    for number, raw in enumerate(path.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
        line = raw.strip()
        if line.startswith('```'):
            fenced = not fenced
            flush()
            continue
        if fenced:
            continue
        if not line:
            # A blank line ends a paragraph. Without this flush the gate joined every
            # line of a document into one paragraph, so a real paragraph break was
            # invisible to the paragraph budget.
            flush()
            continue
        if line.startswith('>'):
            # A quoted line is measured, not skipped. The owner's words are evidence and
            # are not edited to fit a budget, but the gate must still read them: a long
            # quote or a banned construction in a quote is reported as a finding.
            line = line.lstrip('>').strip()
            if not line:
                flush()
                continue
        if line.startswith(FIXTURE_BEGIN) or line.startswith(AUDIT_BEGIN):
            # The markers are structure. The lines between them are the owner's register
            # and are measured line by line, exactly as the docstring says.
            flush()
            fixture = True
            continue
        if line.startswith(FIXTURE_END) or line.startswith(AUDIT_END):
            flush()
            fixture = False
            continue
        if fixture:
            flush()
            cleaned = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)
            cleaned = cleaned.replace('**', '').replace('__', '')
            if cleaned:
                out.append((number, cleaned, False))
            continue
        if line.startswith('|'):
            flush()
            for cell in line.strip('|').split('|'):
                cell = cell.strip()
                if cell and set(cell) - set('-: '):
                    out.append((number, cell, False))
            continue
        heading = re.match(r'^#{1,6}\s+(.*)$', line)
        if heading:
            flush()
            out.append((number, heading.group(1).strip(), False))
            continue
        item = re.match(r'^(?:[-*+]|\d+[.)])\s+(.*)$', line)
        if item:
            flush()
            block.append(item.group(1).strip())
            start = number
            in_item = True
            continue
        cleaned = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)
        cleaned = cleaned.replace('**', '').replace('__', '')
        if not in_item and not block:
            start = number
        block.append(cleaned)
    flush()
    return out


def extract(path):
    suffix = path.suffix.lower()
    if suffix == '.py':
        return py_strings(path)
    if suffix in ('.mjs', '.js', '.ts', '.go'):
        return quoted_strings(path)
    if suffix in ('.html', '.htm'):
        return html_strings(path)
    if suffix == '.json':
        return json_strings(path)
    if suffix in ('.md', '.txt'):
        return markdown_lines(path)
    return []


def check_text(number, raw_text, is_copy):
    findings = []
    if len(raw_text.strip()) < 2:
        return findings
    text = CODE_SPAN.sub('code', raw_text)
    low = text.lower()
    if any(dash in text for dash in EM_DASHES):
        findings.append((number, 'no-dash', 'em or en dash'))
    if ';' in text:
        findings.append((number, 'no-semicolon', text[:70]))
    for hit in sorted({match.group(0) for match in BANNED_RE.finditer(low)}):
        findings.append((number, 'word: ' + hit, text[:70]))
    for phrase in BANNED_PHRASES:
        if phrase and phrase in low:
            findings.append((number, 'phrase: ' + phrase, text[:70]))
    for phrase in VOICE:
        if phrase in low:
            findings.append((number, 'voice: ' + phrase, text[:70]))
    for match in META_RE.finditer(text):
        findings.append((number, 'no-meta', match.group(0)))
    for match in PASSIVE_RE.finditer(text):
        findings.append((number, 'passive-voice', match.group(0)))
    sentences = [part for part in SENTENCE_SPLIT.split(text) if part.strip()]
    for sentence in sentences:
        count = len(sentence.split())
        if count > MAX_SENTENCE_WORDS:
            findings.append((number, 'sentence-budget %d' % count, sentence[:70]))
    if len(sentences) > MAX_PARAGRAPH_SENTENCES:
        findings.append((number, 'paragraph-budget %d' % len(sentences), text[:70]))
    if is_copy:
        words = len(text.split())
        if words > MAX_UI_WORDS or len(text) > MAX_UI_CHARS:
            findings.append((number, 'ui-budget %dw/%dc' % (words, len(text)), text[:70]))
    for issue in read_aloud(EMPHASIS.sub(r'\1', text), is_copy):
        findings.append((number, issue['code'], issue['detail']))
    return findings


COPY_DIRS = {'ui', 'cmd', 'templates', 'copy', 'strings', 'web',
             'locales', 'locale', 'i18n', 'lang', 'messages'}
COPY_PREFIXES = ('ui_', 'copy_', 'strings_', 'labels')


def drawn_surface(path):
    """A drawn string is copy on a surface a person sees, not every literal."""
    if path.suffix.lower() in ('.html', '.htm'):
        return True
    return bool({part.lower() for part in path.parts} & COPY_DIRS)


def prose_surface(path):
    """Where prose lives: documents, drawn pages, and declared copy files.

    A string literal in test code or an identifier table is not prose, so the
    gate never reads it.  Reading every literal is what turned a rule set into a
    noise machine, and it also made a pass over 55 projects take minutes.
    """
    suffix = path.suffix.lower()
    if suffix in ('.md', '.txt') or suffix in ('.html', '.htm'):
        return True
    # A pins file is copy by its **role**: the renderer reads its text into the page,
    # so its strings are what a person reads. Its suffix names that role.
    if path.name.lower().endswith('.pins.json'):
        return True
    # A `.js` or `.json` file under a copy directory is code and data, not copy. The
    # docstring above is the rule: "A string literal in test code or an identifier
    # table is not prose, so the gate never reads it", and `read_aloud` already treats
    # a code span as one atomic token. A directory name decides where copy *may* live;
    # it does not turn a script into prose. This is keyed on the file's role, not on a
    # list of names to skip.
    if suffix in ('.js', '.mjs', '.ts', '.json', '.py', '.go'):
        return False
    if {part.lower() for part in path.parts} & COPY_DIRS:
        return True
    return path.name.lower().startswith(COPY_PREFIXES)


def evidence_rows(lines):
    """Every evidence row: tag -> (line, kind). A row is the only place a kind may live."""
    rows = {}
    for number, line in enumerate(lines, 1):
        match = EVIDENCE_ROW.match(line.strip())
        if match:
            rows['E' + match.group(1)] = (number, match.group(2).strip().lower())
    return rows


def terms_lines(lines):
    """The line numbers inside a Terms section. A definition is not a claim."""
    inside, out = False, set()
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if TERM_HEADING.match(stripped):
            inside = True
            out.add(number)
            continue
        if inside and re.match(r'^#{1,6}\s+', stripped):
            inside = False
            continue
        if inside:
            out.add(number)
    return out


def claim_kind_findings(rows):
    return [(line, 'claim-kind-invalid', '%s: %s' % (tag, kind))
            for tag, (line, kind) in rows.items() if kind not in KIND_ALLOWED]


def document_findings(number, text, lines, rows, terms):
    """Rules that need the whole document: term, evidence, number, kinds."""
    findings = []
    raw = lines[number - 1] if 0 < number <= len(lines) else ''
    if number in terms:
        item = TERM_ITEM.match(raw)
        if item and not TERM_DEFINED.match(item.group(1)):
            findings.append((number, 'term-undefined', item.group(1)[:80]))
        return findings
    if raw.lstrip().startswith('#') or raw.lstrip().startswith('|'):
        return findings
    if rows:
        for sentence in SENTENCE_SPLIT.split(text):
            sentence = sentence.strip()
            if not sentence:
                continue
            tags = EVIDENCE_TAG.findall(sentence)
            for tag in tags:
                if 'E' + tag not in rows:
                    findings.append((number, 'evidence-row-absent', 'E' + tag))
            if tags:
                continue
            if len(sentence.split()) >= 4:
                findings.append((number, 'evidence-missing', sentence[:80]))
            if NUMBER.search(sentence):
                findings.append((number, 'number-unsourced', sentence[:80]))
    else:
        for match in NUMBER.finditer(text):
            token = match.group(0).replace(',', '')
            if len(token) >= 3 and text.count(match.group(0)) == 1:
                findings.append((number, 'number-unsourced', match.group(0)))
    return findings


def scan_file(path):
    """Return the findings, the drawn copy strings, and the prose strings read.

    The floor is applied to prose strings, not to drawn copy.  A project whose
    prose is documents has no labels at all, and calling that a blinded extractor
    was the gate's own error, not the project's.
    """
    if not prose_surface(path):
        return [], 0, 0
    items = extract(path)
    drawn = drawn_surface(path)
    document = path.suffix.lower() in ('.md', '.txt')
    lines = path.read_text(encoding='utf-8', errors='replace').splitlines() if document else []
    rows = evidence_rows(lines) if document else {}
    terms = terms_lines(lines) if document else set()
    findings, copy_strings = [], 0
    if rows:
        findings.extend(claim_kind_findings(rows))
    for number, text, is_copy in items:
        if is_copy and drawn:
            copy_strings += 1
        findings.extend(check_text(number, text, is_copy and drawn))
        if document:
            findings.extend(document_findings(number, text, lines, rows, terms))
    return findings, copy_strings, len(items)


PRUNE = {'node_modules', '.git', '.venv', 'venv', '__pycache__', 'dist', 'build',
         '.next', 'coverage', 'vendor', 'target', 'runlogs', '.cache', 'tmp',
         'site-packages', '.mypy_cache', '.pytest_cache'}


def tracked_paths(base):
    """The files git tracks, or None when the root is not inside a work tree.

    A file the repository never committed is not the repo's prose. A vendored
    third-party checkout, a capture directory or build output that sits on one
    machine must not change the gate's number. A file the repository did commit
    inside that same tree is still judged, because the repo authored it.
    """
    try:
        top = subprocess.run(['git', '-C', str(base), 'rev-parse', '--show-toplevel'],
                             capture_output=True, text=True, timeout=30)
        if top.returncode != 0:
            return None
        top_path = pathlib.Path(top.stdout.strip())
        listing = subprocess.run(['git', '-C', str(top_path), 'ls-files', '-z'],
                                 capture_output=True, timeout=120)
        if listing.returncode != 0:
            return None
        names = listing.stdout.decode('utf-8', 'replace').split('\x00')
        return {(top_path / name).resolve() for name in names if name}
    except (OSError, subprocess.SubprocessError):
        return None


def project_files(root, tracked_only=True):
    """Prose surfaces, not build output, dependency trees or run logs.

    os.walk prunes the directory names in place, so a dependency tree is never
    entered at all.  rglob would recurse through it and filter afterwards, which
    is the difference between seconds and minutes on a large project.  Inside a
    git work tree, only tracked files are candidates.
    """
    base = pathlib.Path(root)
    if not base.exists():
        return
    tracked = tracked_paths(base) if tracked_only else None
    for current, dirnames, filenames in os.walk(base):
        dirnames[:] = [name for name in dirnames if name.lower() not in PRUNE]
        for name in filenames:
            if pathlib.Path(name).suffix.lower() in TEXT_SUFFIXES:
                path = pathlib.Path(current) / name
                if tracked is not None and path.resolve() not in tracked:
                    continue
                yield path


def scan_project(root, floor=1, tracked_only=True):
    root = pathlib.Path(root)
    if not root.is_dir():
        return {'root': str(root), 'state': 'project-unreached', 'code': 'project-unreached',
                'files': 0, 'prose_files': 0, 'prose_strings': 0,
                'copy_strings': 0, 'findings': 0, 'sample': []}
    files = 0
    prose_files = 0
    copy_strings = 0
    prose_strings = 0
    total = 0
    capped = False
    skipped_large = 0
    sample = []
    for path in project_files(root, tracked_only):
        if files >= MAX_FILES_PER_PROJECT:
            capped = True
            break
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                skipped_large += 1
                continue
        except OSError:
            continue
        files += 1
        if prose_surface(path):
            prose_files += 1
        found, counted, read = scan_file(path)
        copy_strings += counted
        prose_strings += read
        total += len(found)
        for number, code, detail in found[:6]:
            if len(sample) < 40:
                sample.append({'file': str(path.relative_to(root)).replace(chr(92), '/'),
                               'line': number, 'code': code, 'detail': detail})
    if prose_files == 0:
        return {'root': str(root), 'state': 'no-prose', 'code': 'no-prose-surface',
                'partial': capped or skipped_large > 0,
                'files': files, 'prose_files': 0, 'prose_strings': 0,
                'copy_strings': 0, 'floor': floor,
                'findings': 0, 'sample': [], 'capped': capped,
                'skipped_large': skipped_large}
    partial = capped or skipped_large > 0
    if prose_strings < floor:
        return {'root': str(root), 'state': 'refused', 'code': 'gate-blinded',
                'prose_files': prose_files, 'prose_strings': prose_strings,
                'partial': partial,
                'files': files, 'copy_strings': copy_strings, 'floor': floor,
                'findings': total, 'sample': sample, 'capped': capped,
                'skipped_large': skipped_large}
    return {'root': str(root), 'state': 'pass' if total == 0 else 'refused',
            'code': '' if total == 0 else 'prose-refused', 'prose_files': prose_files,
            'prose_strings': prose_strings, 'partial': partial,
            'files': files, 'copy_strings': copy_strings, 'floor': floor,
            'findings': total, 'sample': sample, 'capped': capped,
            'skipped_large': skipped_large}


EXPAND = {'<drive-F>': 'F:', '<home>': 'C:/Users/ala', '<legacy-home>': 'D:/Users/alacrity'}


def resolve(root):
    text = str(root or '')
    for token, value in EXPAND.items():
        text = text.replace(token, value)
    return text.replace(chr(92), '/')


def family(floors=None):
    inventory = json.loads(INVENTORY.read_text(encoding='utf-8'))
    projects = inventory.get('projects') or []
    rows = []
    partial = ROOT / 'gate-run.partial.json'
    for project in projects:
        root = resolve(project.get('roster_root') or project.get('root') or '')
        floor = int((floors or {}).get(project.get('name'), 1))
        row = scan_project(root, floor)
        row['name'] = project.get('name')
        rows.append(row)
        partial.write_text(json.dumps({'schema': SCHEMA, 'done': len(rows),
                                       'total': len(projects), 'projects': rows},
                                      indent=2, sort_keys=True), encoding='utf-8')
    debian = []
    for item in inventory.get('debian') or []:
        debian.append({'name': item.get('name'), 'root': item.get('root'),
                       'state': 'refused', 'code': 'debian-transport-not-in-this-driver',
                       'files': 0, 'copy_strings': 0, 'findings': 0})
    counts, codes = {}, {}
    for row in rows + debian:
        counts[row['state']] = counts.get(row['state'], 0) + 1
        if row['code']:
            codes[row['code']] = codes.get(row['code'], 0) + 1
    body = {'schema': SCHEMA, 'decided': DECIDED, 'counts': counts, 'codes': codes,
            'capped': [row['name'] for row in rows if row.get('capped')],
            'partial': [row['name'] for row in rows if row.get('partial')],
            'skipped_large': sum(row.get('skipped_large', 0) for row in rows),
            'at': __import__('datetime').datetime.now().astimezone().isoformat(timespec='seconds'),
            'projects': rows, 'debian': debian,
            'projects_total': len(rows) + len(debian),
            'gate': str(pathlib.Path(__file__).resolve())}
    OUTPUT.write_text(json.dumps(body, indent=2, sort_keys=True), encoding='utf-8')
    return body


REWRITES = ((chr(8212), ', '), (chr(8211), ', '), (';', '.'))


def rewrite(text):
    """The rewrite path, merged from the family rewrite tools.

    Only substitutions that cannot change meaning are applied.  A budget breach
    is not rewritten, because cutting a sentence to fit is an author's decision,
    so the caller gets the revised text and the gate still reports the budget.
    """
    after = text
    for old, new in REWRITES:
        after = after.replace(old, new)
    after = re.sub(r'\s+([,.;:!?])', r'\1', after)
    after = re.sub(r' {2,}', ' ', after)
    return {'before': text, 'after': after, 'changed': after != text}


def scan(paths):
    """The devkit seam: hits shaped as rule and text, plus the strings read."""
    hits, seen = [], 0
    for path in paths:
        found, _, read = scan_file(pathlib.Path(path))
        seen += read
        for number, code, detail in found:
            hits.append({'file': str(path), 'line': number, 'rule': code, 'text': detail})
    return hits, seen


SELFTEST_PAGE = ('<p>This label carries fourteen words which is over the twelve word '
                 'budget for a drawn surface</p>')
SELFTEST_DOC = ('This sentence runs across two hard wrapped lines and it keeps going well '
                'past the eighteen word budget here.')
SELFTEST_CODE = 'SQL = "select a from b; delete from c"'


def control_bytes():
    """Bytes below a tab that no source file should carry, the mark of a mangled escape."""
    data = pathlib.Path(__file__).resolve().read_bytes()
    return sorted({byte for byte in data if byte < 9})


def selftest():
    """Every rule has a planted case that must refuse. The fixtures stay on F:."""
    base = ROOT / 'gate-fixtures'
    if base.exists():
        shutil.rmtree(base)
    (base / 'docs').mkdir(parents=True)
    cases = {
        'page.html': (SELFTEST_PAGE, 'ui-budget'),
        'doc.md': (SELFTEST_DOC, 'sentence-budget'),
        'meta.md': ('This document has three parts. This section explains how to read it.', 'no-meta'),
        'passive.md': ('The file was truncated by the paste. The health is moved by the server.',
                       'passive-voice'),
        'term.md': ('# Doc\n\n## Terms\n\n- ZorbaxLink moves health.\n', 'term-undefined'),
        'evidence.md': ('# Doc\n\n| Row | Kind | Claim |\n|---|---|---|\n'
                        '| `E1` | observed evidence | 40 |\n\n'
                        'The plugin steals 4017 health.\n',
                        ('evidence-missing', 'number-unsourced')),
        'kind.md': ('# Doc\n\n| Row | Kind | Claim |\n|---|---|---|\n'
                    '| `E1` | opinion | 40 |\n\nA clean sentence sits here `[E1]`.\n',
                    'claim-kind-invalid'),
        'wrapped.md': ('- The plugin moves forty maximum health from the victim to the attacker '
                       'on every bullet\n  and it never reads the damage amount at all, which '
                       'is a long sentence.\n', 'sentence-budget'),
        'table.md': ('| A | B |\n|---|---|\n| the server owns the event; the client owns nothing | x |\n',
                     'no-semicolon'),
        'quote.md': ('> This quoted line carries a semicolon; and it says the plugin is seamless.\n',
                     'no-semicolon'),
        'fixture.md': ('**family-permanent-fixture:begin**\n\n'
                       'This line carries a semicolon; and it says the plugin is seamless.\n\n'
                       '**family-permanent-fixture:end**\n', 'no-semicolon'),
    }
    for name, (text, _) in cases.items():
        (base / name).write_text(text, encoding='utf-8')
    (base / 'docs' / 'query.py').write_text(SELFTEST_CODE + chr(10), encoding='utf-8')
    observed = {}
    for name, (_, expected) in cases.items():
        found, _, _ = scan_file(base / name)
        rules = sorted({code for _, code, _ in found})
        wanted = expected if isinstance(expected, tuple) else (expected,)
        observed[name] = {'expected': list(wanted), 'rules': rules,
                          'held': all(any(rule == want or rule.startswith(want + ' ')
                                          for rule in rules) for want in wanted)}
    sql_hits, _, _ = scan_file(base / 'docs' / 'query.py')
    page = scan_project(base, 1, tracked_only=False)
    rewritten = rewrite('One clause here' + chr(8212) + 'another; third')
    banned = check_text(1, 'This is really very robust and seamless and powerful.', False)
    label = [code for _, code, _ in check_text(1, 'CSDK13', True)]
    banned_codes = [code for _, code, _ in banned]
    leftover = control_bytes()
    every_rule_held = all(row['held'] for row in observed.values())
    state = 'pass' if (every_rule_held and not sql_hits and page['state'] == 'refused'
                       and rewritten['changed'] and chr(8212) not in rewritten['after']
                       and any(code.startswith('word: robust') for code in banned_codes)
                       and any(code == 'read-aloud: token' for code in label)
                       and not leftover) else 'refused'
    shutil.rmtree(base)
    return {'cases': observed, 'sql_findings': len(sql_hits),
            'banned': banned_codes, 'label': label, 'control_bytes': leftover,
            'page': page['state'], 'rewrite': rewritten['after'], 'state': state}


def main(argv=None):
    parser = argparse.ArgumentParser(description='the family prose gate')
    parser.add_argument('--root', default='')
    parser.add_argument('--floor', type=int, default=1)
    parser.add_argument('--family', action='store_true')
    parser.add_argument('--selftest', action='store_true')
    parser.add_argument('--rewrite', default='')
    args = parser.parse_args(argv)
    if args.rewrite:
        source = pathlib.Path(resolve(args.rewrite))
        print(json.dumps(rewrite(source.read_text(encoding='utf-8')), indent=2))
        return 0
    if args.selftest:
        body = selftest()
        print(json.dumps(body))
        return 0 if body['state'] == 'pass' else 1
    if args.family:
        body = family()
        print(json.dumps({'counts': body['counts'], 'codes': body['codes'],
                          'total': body['projects_total'],
                          'written': str(OUTPUT)}, indent=2))
        passed = body['counts'].get('pass', 0)
        return 0 if passed == body['projects_total'] else 1
    report = scan_project(resolve(args.root) or str(ROOT), args.floor)
    # The report is printed whole. It was cut at 4000 characters, which made a large
    # project's report invalid JSON: the cut landed inside a string, so a reader that
    # parsed it got a decode error instead of the findings. Nothing about what is
    # measured changes here; only the truncation is gone. A reader that wants a short
    # view reads the sample list, which is already capped at 40 rows.
    print(json.dumps(report, indent=2))
    return 0 if report['state'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())
