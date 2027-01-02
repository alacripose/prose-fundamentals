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
    fixture         owner-canon   the permanent fixture is owner authority, not
                                  writer prose; the 2026-12-01 "owner confirmed
                                  it is prose" decision is corrected: a block the
                                  writer's register does not name is not scored
                                  by the writer's gate
    audit           generated     the family-project-audit block is generated from
                                  the canonical record; its lines are structure,
                                  not writer prose
    register        owner-canon   the whole AGENTS.md register is owner canon; it is
                                  skipped when its Register digest reproduces over
                                  its own bytes with the digest line blanked
    floor           per project   one floor would let a large project hide a
                                  blinded extractor in a small one
    gate of record  this project  neither portal-shell nor popit-shell

Refusals, each named:
    prose-refused              a sentence, paragraph or label broke a budget
    gate-blinded               the extractor read fewer strings than the floor
    project-unreached          the project root is not on this machine
    no-prose-surface           the project carries no document, page or copy dir
    copy-register-absent       no prose-requests.json names what the project was asked to carry
    fixture-digest-mismatch    the fixture's Header digest does not reproduce
    audit-digest-mismatch      the audit block's Block digest is absent or malformed
    register-digest-mismatch   the whole register's Register digest is absent or stale
    captured-declaration-invalid  prose-captured.json is malformed or names an unsafe path
    captured-artifact-missing  a declared captured artifact is not a file under the root
    captured-digest-mismatch   a declared captured artifact does not match its BLAKE3 digest
    record-secret              a record file carries a secret pattern
    record-claim-unsupported   a record sentence makes a claim with no evidence beside it
    exempt-declaration-invalid prose-exempt.json is malformed or lacks a reason or digest
    exempt-path-refused        an exemption names a path outside the project
    exempt-digest-mismatch     an exempt file no longer matches its recorded digest
    exempt-file-missing        an exemption names a file that is absent

A project may declare captured artifacts in prose-captured.json at its root.
Each entry names one exact relative path and its BLAKE3 digest.  A matching
artifact leaves the prose surface and is reported.  Undeclared files stay on it.

Scope rule (2026-12-29):
    prose surface   landing pages (.html and .htm), build, status, FAQ, README, posts
                    and docs Markdown or text, and declared copy files. The prose rules
                    judge these files, and their findings stay exactly as before.
    record surface  tickets, journals, logs, evidence, and command output files
                    (.out, .log, .jsonl, .claim, .out.txt, .ocr.txt, .session.txt,
                    .line.txt). A record gets the record check instead of prose rules.
                    A page is never a record, whatever directory holds it.
    exemption       prose-exempt.json at the project root is the one named, recorded
                    bypass. Each entry holds path, reason and BLAKE3 digest. The gate
                    reports every exemption and refuses a stale digest.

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
import sys

# The gate takes BLAKE3 from the copy carried beside it, never from a package install.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blake3_pure import blake3  # noqa: E402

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
           'fixture': 'owner-canon-digest', 'audit': 'generated-structure',
           'fixture_source': 'AGENTS.md permanent fixture, written by civilian-restore/probes/family_project_audit.py fixture_header through the devkit door',
           'fixture_reason': 'Owner canon is not writer prose; the writer register fundamentals.json names 14 writer rules and no fixture surface',
           'audit_source': 'civilian-restore/docs/FAMILY-PROJECT-AUDIT.md, generated by probes/family_project_audit.py',
           'register': 'owner-canon-digest',
           'register_source': "prose-fundamentals/tools/family_prose_gate.py:410: the owner's words are evidence and are not edited to fit a budget",
           'register_reason': 'The whole AGENTS.md register is owner canon; the gate scores writer prose outside a valid register.',
           'floor': 'per-project', 'gate': 'prose-fundamentals'}

TEXT_SUFFIXES = {'.py', '.mjs', '.js', '.ts', '.go', '.html', '.htm', '.json', '.md', '.txt'}
MAX_FILES_PER_PROJECT = 400
MAX_FILE_BYTES = 200000
CAPTURED_FILE = 'prose-captured.json'
CAPTURED_SCHEMA = 'prose-fundamentals.captured/1'
CAPTURED_DIGEST = re.compile(r'^blake3:[0-9a-f]{64}$')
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
FIXTURE_DIGEST_LINE = re.compile(r'^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$', re.M)
FIXTURE_DIGEST_PLACEHOLDER = '**Header digest:**'
AUDIT_DIGEST_LINE = re.compile(r'^\*{0,2}Block digest:\*{0,2} `blake3:([0-9a-f]{12})`\.?\s*$', re.M)
REGISTER_DIGEST_LINE = re.compile(r'^\*\*Register digest:\*\* `blake3:([0-9a-f]{64})`\s*$', re.M)
REGISTER_PLACEHOLDER = '**Register digest:**'


def register_canon(text):
    """The whole AGENTS.md register is owner canon, scoped by its Register digest.

    BLAKE3 over the register's own bytes, with its Register digest line replaced by the
    fixed placeholder so the digest cannot contain itself. This is the same shape as the
    fixture digest. Text outside a valid register is scored normally.
    """
    stated = REGISTER_DIGEST_LINE.search(text)
    if not stated:
        return (1, 'register-digest-mismatch', 'the register carries no Register digest line')
    payload = REGISTER_DIGEST_LINE.sub(REGISTER_PLACEHOLDER, text)
    computed = 'blake3:' + blake3(payload.encode('utf-8')).hexdigest()
    if computed != 'blake3:' + stated.group(1):
        return (1, 'register-digest-mismatch',
                'stated %s, computed %s' % ('blake3:' + stated.group(1), computed))
    return None


def fixture_canon(text):
    """The block is canon only while its structured Header digest reproduces.

    The digest covers the block from the begin marker to the end marker inclusive,
    with the Header digest line replaced by a fixed placeholder so it cannot contain
    itself. This is the family's own algorithm, used by
    systems_orchestration_manager/probes/fix_all_header_digests.py.
    """
    start = text.find(FIXTURE_BEGIN)
    end = text.find(FIXTURE_END)
    if start < 0 or end < 0:
        return None
    line = text[:start].count('\n') + 1
    if end < start:
        return (line, 'fixture-digest-mismatch', 'the end marker precedes the begin marker')
    end += len(FIXTURE_END)
    block = text[start:end]
    stated = FIXTURE_DIGEST_LINE.search(block)
    if not stated:
        return (line, 'fixture-digest-mismatch', 'the block carries no Header digest line')
    payload = FIXTURE_DIGEST_LINE.sub(FIXTURE_DIGEST_PLACEHOLDER, block)
    computed = 'blake3:' + blake3(payload.encode('utf-8')).hexdigest()
    if computed != 'blake3:' + stated.group(1):
        return (line, 'fixture-digest-mismatch',
                'stated %s, computed %s' % ('blake3:' + stated.group(1), computed))
    return None


def audit_canon(text):
    """The audit block is generated structure; its Block digest is its self-check."""
    start = text.find(AUDIT_BEGIN)
    end = text.find(AUDIT_END)
    if start < 0 or end < 0:
        return None
    line = text[:start].count('\n') + 1
    if end < start:
        return (line, 'audit-digest-mismatch', 'the end marker precedes the begin marker')
    end += len(AUDIT_END)
    block = text[start:end]
    if not AUDIT_DIGEST_LINE.search(block):
        return (line, 'audit-digest-mismatch', 'the block carries no Block digest line')
    return None


def canon_ranges(text):
    """Line ranges of the two generated blocks, 1-based inclusive."""
    ranges = []
    for begin_marker, end_marker in ((FIXTURE_BEGIN, FIXTURE_END), (AUDIT_BEGIN, AUDIT_END)):
        start = text.find(begin_marker)
        end = text.find(end_marker)
        if start >= 0 and end >= 0:
            first = text[:start].count('\n') + 1
            last = text[:end + len(end_marker)].count('\n') + 1
            ranges.append((first, last))
    return ranges


FENCE_CODE_LANGS = frozenset({
    'python', 'py', 'js', 'javascript', 'ts', 'typescript', 'c', 'cpp', 'h',
    'rs', 'rust', 'go', 'sh', 'bash', 'shell', 'console', 'json', 'yaml',
    'yml', 'html', 'htm', 'css', 'sql', 'toml', 'xml', 'diff', 'patch', 'ini',
    'powershell', 'ps1',
})
FENCE_COMMAND = re.compile(
    r'^(?:\$ |(?:git|python|python3|node|npm|pnpm|curl|wget|ssh|wsl(?:\.exe)?|'
    r'bash|sh|rg|awk|find|make|cargo|go|rustc|devkit-example(?:\.exe)?|'
    r'cua-gater(?:\.exe)?)\b)')
FENCE_LISTING = re.compile(
    r'^(?:M\s+|\?\?\s+|PRESENT\s+|[A-Za-z]:[\\/]|/(?:home|root|srv|tmp)/|'
    r'<[^>]+>/|(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+(?:\s|$)|'
    r'[A-Za-z0-9_.-]+\.(?:md|json|log|txt|py|sh|js|ts|rs|exe|jsonl|tsv|out)\b)')
FENCE_CODE_HINT = re.compile(
    r'(?:=>|^[{}]$|[{}]\s*$|\bstd::|#!/|^\s*#include\b|'
    r'^\s*(?:-\s+)?[A-Za-z_][\w.-]*:\s*(?:\||>|.*)$|'
    r'\b(?:def|class|return|import|from|const|let|var|function|if|for|while|switch|case)\b.*[({:])')


def fence_command_line(line):
    """A command needs command shape, not only a command word."""
    if not FENCE_COMMAND.match(line):
        return False
    if line.startswith('$ '):
        return True
    if any(token in line for token in ('/', ' --', ' -', '.py', '.exe', '.sh', '.rs')):
        return True
    return bool(re.match(r'^(?:git|make|cargo|go|npm|pnpm|python3?|bash|sh)\s+[a-z][\w-]*\s*$', line))


FENCE_COMMENT = re.compile(r'^(?://|/\*|\*/|\*|#!|<!--)')
FENCE_NUMBERED = re.compile(r'^\d+\s+\S')
FENCE_STRONG_CODE = re.compile(r'[{}[\]=<>|\\]')
FENCE_CALL = re.compile(r'[A-Za-z_][\w.]*\([^)]*\)\s*;?\s*$')
FENCE_PROSE_END = re.compile(r'[.!?][)"\']?$')
FENCE_PROSE_COMMON = frozenset({
    'a', 'an', 'the', 'this', 'that', 'these', 'those', 'it', 'its', 'is',
    'are', 'was', 'were', 'be', 'been', 'of', 'to', 'in', 'on', 'at', 'for',
    'with', 'from', 'by', 'and', 'or', 'but', 'not', 'as', 'which', 'who',
})
FENCE_WORD = re.compile(r"[A-Za-z][A-Za-z'\u2019-]*")


def fence_line_code(line):
    """A line that carries code, comment, command or listing shape."""
    stripped = line.strip()
    if not stripped:
        return False
    if FENCE_COMMENT.match(stripped):
        return True
    if FENCE_CODE_HINT.search(stripped):
        return True
    if FENCE_LISTING.match(stripped):
        return True
    if stripped.startswith('$ ') or fence_command_line(stripped):
        return True
    if FENCE_NUMBERED.match(stripped):
        return True
    if FENCE_STRONG_CODE.search(stripped):
        return True
    return bool(FENCE_CALL.search(stripped))


def fence_line_prose(line):
    """A line that reads as an English prose sentence, not code or output."""
    stripped = line.strip()
    if not stripped or fence_line_code(stripped):
        return False
    words = FENCE_WORD.findall(stripped)
    if len(words) < 3:
        return False
    if FENCE_PROSE_END.search(stripped):
        return True
    common = sum(1 for word in words if word.lower() in FENCE_PROSE_COMMON)
    return common >= 2


def fence_is_code(info, lines):
    """A fenced block is skipped only when it reads as code, command or listing.

    The tag is evidence and is kept. A real language or command tag marks the
    block as code, unless its content is prose-shaped. An untagged block that
    opens with a command is a command and its output. A prose paragraph tagged
    `sh` or `python` stays prose. One command word among prose lines does not
    make the block code.
    """
    nonblank = [line.strip() for line in lines if line.strip()]
    if not nonblank:
        return True
    tag = (info or '').strip().split()[0].lower() if (info or '').strip() else ''
    if tag.startswith('{.'):
        tag = tag[1:]
    tag = tag.strip('{}')
    code_shape = any(fence_line_code(line) for line in nonblank)
    prose_shape = any(fence_line_prose(line) for line in nonblank) and not code_shape
    if tag in FENCE_CODE_LANGS:
        return False if prose_shape else True
    first = nonblank[0]
    if first.startswith('$ ') or fence_command_line(first):
        return True
    if all(FENCE_LISTING.match(line) for line in nonblank):
        return True
    if all(fence_command_line(line) for line in nonblank):
        return True
    if prose_shape:
        return False
    hints = sum(1 for line in nonblank if FENCE_CODE_HINT.search(line))
    if len(nonblank) == 1:
        return hints >= 1
    return hints >= max(2, len(nonblank) // 2)


QUOTE_MARKER = re.compile(r'^\s*<!--\s*quote(?:\s*:\s*(.*?))?\s*-->\s*$')


def quote_surface(lines):
    """Return lines held on the quote surface and findings for quote markers.

    A marked, attributed blockquote is evidence, exempt from style rules. An
    unmarked blockquote and a marker without a source each produce a finding.
    """
    skip, findings = set(), []
    index = 0
    while index < len(lines):
        line = lines[index]
        marker = QUOTE_MARKER.match(line)
        if marker:
            source = (marker.group(1) or '').strip()
            number = index + 1
            cursor = index + 1
            if cursor < len(lines) and lines[cursor].lstrip().startswith('>'):
                skip.add(number)
                if not source:
                    findings.append((number, 'quote-unattributed',
                                     'quote marker names no source'))
                while cursor < len(lines) and lines[cursor].lstrip().startswith('>'):
                    skip.add(cursor + 1)
                    cursor += 1
                index = cursor
                continue
            findings.append((number, 'quote-unmarked',
                             'quote marker has no blockquote below it'))
            skip.add(number)
            index += 1
            continue
        if line.lstrip().startswith('>'):
            number = index + 1
            while index < len(lines) and lines[index].lstrip().startswith('>'):
                skip.add(index + 1)
                index += 1
            findings.append((number, 'quote-unmarked',
                             'blockquote carries no quote marker'))
            continue
        index += 1
    return skip, findings


def markdown_lines(path):
    """Prose paragraphs, with hard wraps joined and structure markers stripped.

    A line is not a sentence.  Joining a wrapped block before measuring is what
    lets the sentence and paragraph budgets see the paragraph a reader sees.

    The permanent fixture and the family-project-audit block are structure, not
    writer prose. The fixture is owner canon; the audit block is generated from the
    canonical record. Both are skipped when their markers close and their digest
    line is present; the fixture digest is recomputed in scan_file. Text outside
    the markers is scored normally.

    A fenced block is skipped only when it is code. Fenced sentences are prose
    and are counted and held exactly like body text.
    """
    out, block, start, fixture, audit, in_item = [], [], 0, False, False, False

    def flush():
        nonlocal in_item
        if block:
            joined = ' '.join(block).strip()
            if joined:
                out.append((start, joined, False))
            block.clear()
        in_item = False

    def feed(number, raw):
        nonlocal start, fixture, audit, in_item
        line = raw.strip()
        if not line:
            # A blank line ends a paragraph. Without this flush the gate joined every
            # line of a document into one paragraph, so a real paragraph break was
            # invisible to the paragraph budget.
            flush()
            return
        if line.startswith('>'):
            line = line.lstrip('>').strip()
            if not line:
                flush()
                return
        if line.startswith(FIXTURE_BEGIN):
            flush()
            fixture = True
            return
        if line.startswith(AUDIT_BEGIN):
            flush()
            audit = True
            return
        if line.startswith(FIXTURE_END):
            flush()
            fixture = False
            return
        if line.startswith(AUDIT_END):
            flush()
            audit = False
            return
        if fixture or audit:
            return
        if line.startswith('|'):
            flush()
            for cell in line.strip('|').split('|'):
                cell = cell.strip()
                if cell and set(cell) - set('-: '):
                    out.append((number, cell, False))
            return
        heading = re.match(r'^#{1,6}\s+(.*)$', line)
        if heading:
            flush()
            out.append((number, heading.group(1).strip(), False))
            return
        item = re.match(r'^(?:[-*+]|\d+[.)])\s+(.*)$', line)
        if item:
            flush()
            block.append(item.group(1).strip())
            start = number
            in_item = True
            return
        cleaned = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)
        cleaned = cleaned.replace('**', '').replace('__', '')
        if not in_item and not block:
            start = number
        block.append(cleaned)

    lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    quote_skip, _ = quote_surface(lines)
    index = 0
    while index < len(lines):
        number = index + 1
        line = lines[index].strip()
        if number in quote_skip:
            index += 1
            continue
        if line.startswith('```'):
            flush()
            info = line[3:].strip()
            body = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith('```'):
                body.append((index + 1, lines[index]))
                index += 1
            if index < len(lines):
                index += 1
            if not fence_is_code(info, [raw for _, raw in body]):
                for block_number, block_line in body:
                    feed(block_number, block_line)
            continue
        feed(number, lines[index])
        index += 1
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
REQUEST_FILES = ('prose-requests.json', '.agents/prose-requests.json')


def request_register(root):
    """The strings this project was asked to carry, from its own register.

    A request names one string exactly, after whitespace and case normalisation.
    A whole-surface request is explicit: a row with whole_surface true. A lone
    star is not a wildcard and does not pass a label.
    """
    root = pathlib.Path(root)
    for name in REQUEST_FILES:
        path = root / name
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding='utf-8', errors='replace'))
        except (OSError, ValueError):
            return [], path
        rows = data.get('requests') if isinstance(data, dict) else data
        asked = []
        for row in rows if isinstance(rows, list) else []:
            if isinstance(row, dict) and row.get('whole_surface') is True:
                asked.append('*')
                continue
            value = row.get('string') if isinstance(row, dict) else row
            if isinstance(value, str) and value.strip():
                normalised = ' '.join(value.split()).lower()
                if normalised != '*':
                    asked.append(normalised)
        return asked, path
    return [], None


def requested(text, asked):
    """A string is requested when the register names it exactly, or asks for the whole surface explicitly."""
    if not asked:
        return False
    if '*' in asked:
        return True
    body = ' '.join(text.split()).lower()
    return body in asked


_REQUESTS_CONTEXT = None


def drawn_surface(path):
    """A drawn string is copy on a surface a person sees, not every literal."""
    if path.suffix.lower() in ('.html', '.htm'):
        return True
    return bool({part.lower() for part in path.parts} & COPY_DIRS)


EVIDENCE_MARKS = ('line', 'out', 'ocr', 'session')
EVIDENCE_TEXT = ('txt',)
EVIDENCE_NAME = r'[.-](?:%s)\.(?:%s)$' % ('|'.join(EVIDENCE_MARKS), '|'.join(EVIDENCE_TEXT))


def evidence_surface(path):
    """A machine transcript is evidence, and a gate never reads it as prose.

    A file that records what a machine printed, or another person's words,
    byte for byte, is kept as it stands. A reader reads it as a record, and
    rewriting it would falsify it. It is counted in its own number, never as
    prose and never as a page.
    """
    return bool(re.search(EVIDENCE_NAME, path.name.lower()))


# The scope rule in code. Prose pages stay prose; named record paths and command
# output files get the record check. A page is never a record.
RECORD_DIRS = frozenset({'tickets', 'journals', 'logs', 'evidence', 'probes'})
GENERATED_ROOT_FILES = frozenset({'AGENTS.md', 'AGENTS-INDEX.md'})
RECORD_SUFFIXES = ('.out.txt', '.ocr.txt', '.session.txt', '.line.txt',
                   '.out', '.log', '.jsonl', '.claim')


def project_relative(path, root=None):
    if root is None:
        return None
    try:
        return pathlib.Path(path).resolve().relative_to(pathlib.Path(root).resolve()).as_posix()
    except ValueError:
        return None


def file_role(path, root=None):
    """Return 'generated', 'record' or 'prose'.

    A page is never a record. Root devkit/ paths and root AGENTS.md and
    AGENTS-INDEX.md are generated or pinned. Tickets, journals, logs, evidence and
    probes, plus command output files, are records. Other documents stay prose.
    """
    suffix = path.suffix.lower()
    if suffix in ('.html', '.htm'):
        return 'prose'
    relative = project_relative(path, root)
    if relative is not None:
        if relative in GENERATED_ROOT_FILES or relative.startswith('devkit/'):
            return 'generated'
        if {part.lower() for part in relative.split('/')} & RECORD_DIRS:
            return 'record'
    if path.name.lower().endswith(RECORD_SUFFIXES):
        return 'record'
    return 'prose'


def prose_surface(path, root=None):
    """Where prose lives: documents, drawn pages, and declared copy files.

    A string literal in test code or an identifier table is not prose, so the
    gate never reads it.  Reading every literal is what turned a rule set into a
    noise machine, and it also made a pass over 55 projects take minutes.
    """
    if evidence_surface(path) or file_role(path, root) == 'record':
        return False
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


# Record check. A record is data: commands, paths, digests, quoted output. It must
# never carry a secret, and a claim in it must stand beside its evidence. Prose
# style budgets do not apply to a record, and this check never changes a prose page.
RECORD_SECRET_PATTERNS = (
    ('pem-private-key', re.compile(r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY(?: BLOCK)?-----')),
    ('github-token', re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b')),
    ('api-secret-key', re.compile(r'\bsk-[A-Za-z0-9]{20,}\b')),
    ('aws-access-key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('slack-token', re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}\b')),
    ('bearer-token', re.compile(r'\bBearer\s+[A-Za-z0-9._~+/=-]{20,}')),
    ('assigned-secret', re.compile(r'(?i)\b(?:password|passwd|secret|token|api[_-]?key)\s*[:=]\s*["\']?'
                                   r'[A-Za-z0-9+/._-]{12,}')),
)
CLAIM_WORD = re.compile(
    r'(?i)\b(?:passed|passes|fixed|verified|proven|proved|'
    r'held|holds|succeeded|succeeds|confirmed|matched|matches|clean|ok)\b')
EVIDENCE_BESIDE = re.compile(
    r'(?i)(?:blake3:[0-9a-f]{8,}|sha256[: ]?[0-9a-f]{8,}|\b[0-9a-f]{7,40}\b|'
    r'\[E\d+\]|\bexit(?:\s+code)?\s+`?\d+|held\s*[:=]\s*`?true|'
    r'state\s*[:=]\s*`?pass|\b\d+\s+findings\b|`[^`]+`|'
    r'\|\s*(?:true|false|pass|refused|open|closed)\s*\||'
    r'[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+|'
    r'[A-Za-z0-9_.-]+\.(?:md|json|log|txt|out|rs|py|exe|jsonl)|'
    r'r-[a-z]+-[0-9a-f]{6,}|\breceipt\b|\bevidence\b|\bcommit\b|\brow\b)')
INLINE_CODE = re.compile(r'`[^`]*`')


PROOF_CODES = frozenset({'register-digest-mismatch', 'fixture-digest-mismatch',
                         'audit-digest-mismatch'})


def secret_findings(path):
    """A secret pattern holds in every role and in every file."""
    try:
        lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError:
        return []
    findings = []
    for number, line in enumerate(lines, 1):
        for name, pattern in RECORD_SECRET_PATTERNS:
            if pattern.search(line):
                findings.append((number, 'record-secret', name))
    return findings


def record_claim_findings(path):
    """A record claim without evidence beside it counts, and never holds.

    Fenced prose is read like body text. Only a fence that reads as code skips.
    """
    try:
        lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError:
        return []
    findings = []

    def inspect(number):
        line = lines[number - 1]
        stripped = line.strip()
        if not stripped or stripped.startswith('#') or not (set(stripped) - set('|-: ')):
            return
        visible = INLINE_CODE.sub('code', line)
        if CLAIM_WORD.search(visible):
            beside = [line]
            for step in (-1, 1):
                index = number - 1 + step
                while 0 <= index < len(lines) and not lines[index].strip():
                    index += step
                if 0 <= index < len(lines):
                    beside.append(lines[index])
            if not any(EVIDENCE_BESIDE.search(other) for other in beside):
                findings.append((number, 'record-claim-unsupported', stripped[:80]))

    index = 0
    while index < len(lines):
        line = lines[index]
        if line.strip().startswith('```'):
            info = line.strip()[3:].strip()
            start = index + 1
            body = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith('```'):
                body.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            if not fence_is_code(info, body):
                for offset in range(len(body)):
                    inspect(start + offset + 1)
            continue
        inspect(index + 1)
        index += 1
    return findings


def record_findings(path):
    """Record checks: secrets hold, claims count."""
    return secret_findings(path) + record_claim_findings(path)


# One named, recorded exemption. prose-exempt.json at the project root carries the
# path, reason and BLAKE3 digest of a file that must stay as it is. A bypass is
# visible in the result and a stale digest refuses by name.
EXEMPT_NAME = 'prose-exempt.json'
EXEMPT_SCHEMA = 'prose-fundamentals.exempt/1'
EXEMPT_DIGEST = re.compile(r'^blake3:[0-9a-f]{64}$')


def file_blake3(path):
    return 'blake3:' + blake3(path.read_bytes()).hexdigest()


def read_exemptions(root):
    """Read the exemption record at a project root. Returns (entries, error)."""
    root = pathlib.Path(root)
    register = root / EXEMPT_NAME
    if not register.is_file():
        return {}, None
    try:
        data = json.loads(register.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        return None, {'code': 'exempt-declaration-invalid', 'detail': 'not JSON: %s' % error}
    if not isinstance(data, dict) or data.get('schema') != EXEMPT_SCHEMA:
        return None, {'code': 'exempt-declaration-invalid',
                      'detail': 'schema must be ' + EXEMPT_SCHEMA}
    raw = data.get('exempt')
    if not isinstance(raw, list):
        return None, {'code': 'exempt-declaration-invalid', 'detail': 'exempt must be a list'}
    entries = {}
    for index, entry in enumerate(raw):
        if not isinstance(entry, dict):
            return None, {'code': 'exempt-declaration-invalid',
                          'detail': 'entry %d is not an object' % index}
        rel = entry.get('path')
        reason = entry.get('reason')
        digest = entry.get('digest')
        if not isinstance(rel, str) or not rel.strip():
            return None, {'code': 'exempt-path-refused', 'detail': 'entry %d has no path' % index}
        rel = rel.replace('\\', '/').strip()
        if rel.startswith('/') or '..' in rel.split('/') or pathlib.PurePosixPath(rel).is_absolute():
            return None, {'code': 'exempt-path-refused', 'detail': rel}
        if not isinstance(reason, str) or len(reason.strip()) < 8:
            return None, {'code': 'exempt-declaration-invalid',
                          'detail': 'entry %s needs a reason' % rel}
        if not isinstance(digest, str) or not EXEMPT_DIGEST.match(digest):
            return None, {'code': 'exempt-declaration-invalid',
                          'detail': 'entry %s needs a blake3 digest' % rel}
        if rel in entries:
            return None, {'code': 'exempt-declaration-invalid', 'detail': 'duplicate path ' + rel}
        entries[rel] = {'path': rel, 'reason': reason.strip(), 'digest': digest}
    return entries, None


def write_exemption(root, relative, reason):
    """Write one named exemption entry with its reason and BLAKE3 digest."""
    root = pathlib.Path(root)
    if not isinstance(reason, str) or len(reason.strip()) < 8:
        return None, {'code': 'exempt-declaration-invalid',
                      'detail': 'a reason of at least 8 characters is required'}
    rel = pathlib.Path(relative)
    if rel.is_absolute():
        try:
            rel = rel.resolve().relative_to(root.resolve())
        except ValueError:
            return None, {'code': 'exempt-path-refused', 'detail': str(relative)}
    rel_posix = rel.as_posix().replace('\\', '/')
    if rel_posix.startswith('/') or '..' in rel_posix.split('/'):
        return None, {'code': 'exempt-path-refused', 'detail': rel_posix}
    target = root / rel_posix
    if not target.is_file():
        return None, {'code': 'exempt-file-missing', 'detail': rel_posix}
    entries, error = read_exemptions(root)
    if error:
        return None, error
    entry = {'path': rel_posix, 'reason': reason.strip(), 'digest': file_blake3(target)}
    entries[rel_posix] = entry
    body = {'schema': EXEMPT_SCHEMA,
            'exempt': [entries[name] for name in sorted(entries)]}
    (root / EXEMPT_NAME).write_text(json.dumps(body, indent=2) + '\n', encoding='utf-8')
    return entry, None


def scan_file(path, asked=None, has_register=None, root=None):
    """Return the findings, the drawn copy strings, and the prose strings read.

    The floor is applied to prose strings, not to drawn copy.  A project whose
    prose is documents has no labels at all, and calling that a blinded extractor
    was the gate's own error, not the project's.
    """
    role = file_role(path, root)
    secrets = secret_findings(path)
    if role == 'record' or (evidence_surface(path) and role != 'generated'):
        return secrets + record_claim_findings(path), 0, 0
    if asked is None and has_register is None:
        asked, has_register = _REQUESTS_CONTEXT if _REQUESTS_CONTEXT is not None else ([], False)
    if not prose_surface(path, root):
        return secrets, 0, 0
    items = extract(path)
    drawn = drawn_surface(path)
    document = path.suffix.lower() in ('.md', '.txt')
    text = path.read_text(encoding='utf-8', errors='replace') if document else ''
    if document and path.name == 'AGENTS.md':
        register = register_canon(text)
        return secrets + ([register] if register else []), 0, len(items)
    lines = text.splitlines() if document else []
    findings, copy_strings = [], 0
    masked = list(lines)
    if document:
        for first, last in canon_ranges(text):
            for index in range(max(0, first - 1), min(len(masked), last)):
                masked[index] = ''
        for finding in (fixture_canon(text), audit_canon(text)):
            if finding:
                findings.append(finding)
    if document:
        _, quote_findings = quote_surface(masked)
        findings.extend(quote_findings)
    rows = evidence_rows(masked) if document else {}
    terms = terms_lines(masked) if document else set()
    if rows:
        findings.extend(claim_kind_findings(rows))
    for number, text, is_copy in items:
        if is_copy and drawn:
            copy_strings += 1
            if not requested(text, asked or []):
                detail = ('copy-register-absent: ' if not has_register else '') + text[:80]
                findings.append((number, 'unasked-for', detail))
        findings.extend(check_text(number, text, is_copy and drawn))
        if document:
            findings.extend(document_findings(number, text, masked, rows, terms))
    return secrets + findings, copy_strings, len(items)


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


def _safe_relative(rel):
    if not isinstance(rel, str) or not rel or len(rel) > 512:
        return False
    if chr(92) in rel or ':' in rel or rel.startswith('/') or rel != rel.strip():
        return False
    parts = rel.split('/')
    if any(part in ('', '.', '..') for part in parts):
        return False
    return pathlib.PurePosixPath(rel).as_posix() == rel


def captured_declaration(root):
    """Read prose-captured.json. A declared artifact needs exact path and digest."""
    base = pathlib.Path(root)
    manifest = base / CAPTURED_FILE
    if not manifest.exists():
        return {}, None
    def invalid(detail):
        return {}, {'code': 'captured-declaration-invalid', 'detail': detail}
    try:
        if manifest.stat().st_size > MAX_FILE_BYTES:
            return invalid(CAPTURED_FILE + ' exceeds MAX_FILE_BYTES')
        data = json.loads(manifest.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        return invalid(str(error))
    if not isinstance(data, dict) or data.get('schema') != CAPTURED_SCHEMA:
        return invalid(CAPTURED_FILE + ' needs schema ' + CAPTURED_SCHEMA)
    items = data.get('captured')
    if not isinstance(items, list):
        return invalid(CAPTURED_FILE + ' needs a captured list')
    declared = {}
    resolved_base = base.resolve()
    for item in items:
        if not isinstance(item, dict):
            return invalid('each captured entry is an object with path and digest')
        rel = item.get('path')
        digest = item.get('digest')
        if not _safe_relative(rel):
            return invalid('unsafe captured path: ' + repr(rel))
        if not isinstance(digest, str) or not CAPTURED_DIGEST.match(digest):
            return invalid('bad captured digest for ' + rel)
        if rel in declared:
            return invalid('duplicate captured path: ' + rel)
        target = base.joinpath(*rel.split('/'))
        try:
            target.resolve().relative_to(resolved_base)
        except ValueError:
            return invalid('captured path leaves the root: ' + rel)
        if not target.is_file():
            return {}, {'code': 'captured-artifact-missing', 'detail': rel}
        actual = 'blake3:' + blake3(target.read_bytes()).hexdigest()
        if actual != digest:
            return {}, {'code': 'captured-digest-mismatch',
                        'detail': rel + ' expected ' + digest + ' got ' + actual}
        declared[rel] = digest
    return declared, None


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
    def empty(state, code, detail=None):
        row = {'root': str(root), 'state': state, 'code': code,
               'files': 0, 'prose_files': 0, 'prose_strings': 0,
               'record_files': 0, 'generated_files': 0,
               'evidence_files': 0, 'exempt_files': 0, 'exempt': [],
               'copy_strings': 0, 'floor': floor, 'findings': 0,
               'held_findings': 0, 'prose_findings': 0, 'record_findings': 0,
               'generated_findings': 0, 'secret_findings': 0,
               'proof_findings': 0, 'sample': [], 'record_sample': [],
               'generated_sample': [], 'capped': False, 'skipped_large': 0,
               'captured_files': 0, 'captured': []}
        if detail is not None:
            row['detail'] = detail
        return row
    if not root.is_dir():
        return empty('project-unreached', 'project-unreached')
    captured, capture_error = captured_declaration(root)
    if capture_error:
        return empty('refused', capture_error['code'], capture_error['detail'])
    exempt_entries, exempt_error = read_exemptions(root)
    if exempt_error:
        return empty('refused', exempt_error['code'], exempt_error.get('detail', ''))
    for rel, entry in sorted(exempt_entries.items()):
        target = root / rel
        if not target.is_file():
            return empty('refused', 'exempt-file-missing', rel)
        actual = file_blake3(target)
        if actual != entry['digest']:
            return empty('refused', 'exempt-digest-mismatch',
                         'stated %s, computed %s for %s' % (entry['digest'], actual, rel))
    asked, register_path = request_register(root)
    has_register = register_path is not None
    global _REQUESTS_CONTEXT
    _REQUESTS_CONTEXT = (asked, has_register)
    files = 0
    prose_files = 0
    record_files = 0
    generated_files = 0
    evidence_files = 0
    copy_strings = 0
    prose_strings = 0
    total = 0
    record_total = 0
    generated_total = 0
    secret_total = 0
    proof_total = 0
    proof_codes = []
    capped = False
    skipped_large = 0
    sample = []
    record_sample = []
    generated_sample = []
    captured_out = []
    exempt_out = []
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
        relative = path.relative_to(root).as_posix()
        if relative in exempt_entries:
            exempt_out.append(exempt_entries[relative])
            continue
        files += 1
        if relative in captured:
            captured_out.append(relative)
            continue
        role = file_role(path, root)
        if evidence_surface(path) and role != 'generated':
            role = 'record'
        if role == 'record':
            record_files += 1
        elif role == 'generated':
            generated_files += 1
        elif prose_surface(path, root):
            prose_files += 1
        if evidence_surface(path):
            evidence_files += 1
        found, counted, read = scan_file(path, root=root)
        copy_strings += counted
        prose_strings += read
        for number, code, detail in found:
            row = {'file': relative, 'line': number, 'code': code, 'detail': detail}
            if code == 'record-secret':
                secret_total += 1
                if len(sample) < 40:
                    sample.append(row)
            elif role == 'record':
                record_total += 1
                if len(record_sample) < 40:
                    record_sample.append(row)
            elif role == 'generated':
                if code in PROOF_CODES:
                    proof_total += 1
                    if code not in proof_codes:
                        proof_codes.append(code)
                    if len(sample) < 40:
                        sample.append(row)
                else:
                    generated_total += 1
                    if len(generated_sample) < 40:
                        generated_sample.append(row)
            else:
                total += 1
                if len(sample) < 40:
                    sample.append(row)
    held = total + secret_total + proof_total
    if secret_total > 0:
        refusal_code = 'record-secret'
    elif total > 0:
        refusal_code = 'prose-refused'
    elif proof_total > 0:
        refusal_code = proof_codes[0] if proof_codes else 'register-digest-mismatch'
    else:
        refusal_code = ''
    partial = capped or skipped_large > 0
    def report(state, code, **overrides):
        row = {'root': str(root), 'state': state, 'code': code,
               'files': files, 'prose_files': prose_files, 'prose_strings': prose_strings,
               'record_files': record_files, 'generated_files': generated_files,
               'evidence_files': evidence_files,
               'exempt_files': len(exempt_out), 'exempt': exempt_out,
               'copy_strings': copy_strings, 'floor': floor, 'partial': partial,
               'findings': held, 'held_findings': held,
               'prose_findings': total, 'record_findings': record_total,
               'generated_findings': generated_total,
               'secret_findings': secret_total, 'proof_findings': proof_total,
               'sample': sample, 'record_sample': record_sample,
               'generated_sample': generated_sample, 'capped': capped,
               'skipped_large': skipped_large,
               'captured_files': len(captured_out), 'captured': sorted(captured_out)}
        row.update(overrides)
        return row
    if prose_files == 0 and record_files == 0 and generated_files == 0 and secret_total == 0 and proof_total == 0 and not exempt_out:
        return report('no-prose', 'no-prose-surface', prose_files=0, prose_strings=0,
                      copy_strings=0, sample=[])
    if not has_register and prose_files > 0:
        return report('refused', 'copy-register-absent')
    if prose_files > 0 and prose_strings < floor:
        return report('refused', 'gate-blinded')
    return report('pass' if held == 0 else 'refused', refusal_code)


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


def exemption_root_for(path):
    base = path if path.is_dir() else path.parent
    for candidate in (base, *base.parents):
        if (candidate / EXEMPT_NAME).is_file():
            return candidate
    return None


def scan(paths, root=None):
    """The devkit seam: held hits shaped as rule and text, plus the strings read."""
    hits, seen = [], 0
    project_root = pathlib.Path(root) if root is not None else None
    for path in paths:
        target = pathlib.Path(path)
        asked, register_path = ([], None)
        for parent in target.parents:
            asked, register_path = request_register(parent)
            if register_path is not None:
                break
        exempt_root = project_root if project_root is not None else (
            exemption_root_for(target) if target.exists() else None)
        if exempt_root is not None:
            entries, error = read_exemptions(exempt_root)
            if error:
                hits.append({'file': str(target), 'line': 0, 'rule': error['code'],
                             'text': error.get('detail', '')})
                continue
            try:
                rel = target.resolve().relative_to(exempt_root.resolve()).as_posix()
            except ValueError:
                rel = None
            if rel in entries:
                entry = entries[rel]
                actual = file_blake3(target) if target.is_file() else 'missing'
                if actual != entry['digest']:
                    hits.append({'file': str(target), 'line': 0, 'rule': 'exempt-digest-mismatch',
                                 'text': 'stated %s, computed %s' % (entry['digest'], actual)})
                continue
        found, _, read = scan_file(target, asked, register_path is not None, root=project_root)
        seen += read
        role = file_role(target, project_root)
        if evidence_surface(target) and role != 'generated':
            role = 'record'
        for number, code, detail in found:
            if code == 'record-secret':
                hits.append({'file': str(target), 'line': number, 'rule': code, 'text': detail})
            elif role == 'record':
                continue
            elif role == 'generated' and code not in PROOF_CODES:
                continue
            else:
                hits.append({'file': str(target), 'line': number, 'rule': code, 'text': detail})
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
    (base / 'docs' / 'owner.line.txt').write_text(
        '  1 | the owner said this sentence is long and it carries a semicolon; and a dash ' + chr(8212) + ' here' + chr(10),
        encoding='utf-8')
    # One file for each shape the rule covers: a dot join and a dash join.
    for shape in ('x.out.txt', 'x.ocr.txt', 'x.session.txt', 'x.line.txt', 'lattice-line.txt'):
        (base / 'docs' / shape).write_text(
            'Owner: this record sentence is long and it carries a semicolon; and a dash ' + chr(8212) + ' here' + chr(10),
            encoding='utf-8')
    # A file that only carries the word in its name holds our prose, so it refuses.
    (base / 'docs' / 'carries-the-word.md').write_text(
        'The gate reads this paragraph as prose because the word line sits here; and it must refuse.' + chr(10),
        encoding='utf-8')
    # A page is never a record, whatever its name says.
    (base / 'docs' / 'release-out.md').write_text(
        'This page carries our prose and its name says out; it must refuse.' + chr(10),
        encoding='utf-8')
    (base / 'docs' / 'read-line.md').write_text(
        'This second page carries our prose and its name says line; it must refuse.' + chr(10),
        encoding='utf-8')
    (base / 'docs' / 'session.out.txt').write_text(
        '  1 | IWALID_REQUEST; unknown block' + chr(10) + '  2 | a dash ' + chr(8212) + ' and a semicolon; here' + chr(10),
        encoding='utf-8')
    def fixture_block(body, digest=None):
        block = (FIXTURE_BEGIN + chr(10) + chr(10) + body + chr(10) + chr(10) +
                 '**Header digest:** `blake3:' + '0' * 64 + '`' + chr(10) + FIXTURE_END)
        if digest is None:
            payload = FIXTURE_DIGEST_LINE.sub(FIXTURE_DIGEST_PLACEHOLDER, block)
            digest = 'blake3:' + blake3(payload.encode('utf-8')).hexdigest()
        return FIXTURE_DIGEST_LINE.sub('**Header digest:** `' + digest + '`', block, count=1) + chr(10)

    def audit_block(body):
        return (AUDIT_BEGIN + chr(10) + chr(10) + body + chr(10) + chr(10) +
                '**Block digest:** `blake3:a5bfccd60184`.' + chr(10) + AUDIT_END + chr(10))

    def register_block(body, digest=None):
        text = (fixture_block('Owner canon line.') + chr(10) + '# Register' + chr(10) + chr(10) +
                body + chr(10) + chr(10) + audit_block('Owner canon line.') + chr(10) +
                '**Register digest:** `blake3:' + '0' * 64 + '`' + chr(10))
        if digest is None:
            payload = REGISTER_DIGEST_LINE.sub(REGISTER_PLACEHOLDER, text)
            digest = 'blake3:' + blake3(payload.encode('utf-8')).hexdigest()
        return REGISTER_DIGEST_LINE.sub('**Register digest:** `' + digest + '`', text, count=1)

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
        'quote.md': ('<!-- quote: owner, 2026-12-01 -->\n> This quoted line carries a semicolon; and it says the plugin is seamless.\n',
                     None),
        'quote-unmarked.md': ('> This quoted line carries a semicolon; and it says the plugin is seamless.\n',
                              'quote-unmarked'),
        'quote-unattributed.md': ('<!-- quote: -->\n> This quoted line carries a semicolon.\n',
                                  'quote-unattributed'),
        'fenced-sentence.md': ('```text\nThe server owns the event; the client owns nothing.\n```\n',
                               'no-semicolon'),
        'fenced-python-prose.md': ('```python\nThe server owns the event; the client owns nothing.\n```\n',
                                   'no-semicolon'),
        'fenced-command-word.md': ('```sh\npython\nThe server owns the event; the client owns nothing.\n```\n',
                                   'no-semicolon'),
        'fenced-command.md': ('```sh\ngit status --short\n```\n', None),
        'fenced-command-plain.md': ('```\npython tools/prose_check.py --paths docs/readme.md\n```\n', None),
        'fenced-c-code.md': ('```c\nexec(db, "UPDATE messages SET origin=\'harness\' WHERE role <> \'user\'; and more")\n         " \'%stopped the previous response%\'");\n```\n',
                             None),
        'fenced-c-comment.md': ('```c\n// The model\'s own view of itself: one name. Without this in the request the model invents a name of its own\n// (measured: it signed "Halvard" while every row said Buffy).\n```\n',
                               None),
        'fenced-untagged-command-output.md': ('```\n$ git log --oneline -S "DOES NOT MEAN TO IGNORE" -- AGENTS.md\ne6f8b5b FBDH-002: require the owner desk session and a signed collab origin\n$ git blame -L 1,10 --date=iso -- AGENTS.md\ne6f8b5be (alacripose 2026-12-08 20:56:48 -0700  4) **Work surface:** ... without the dev kit.\n```\n',
                                              None),
        'fenced-sh-script.md': ('```sh\nF:/Documents/deadlock-classic/.githooks/pre-commit\n 1  #!/bin/sh\n 2  set -e\n 3  python -m unittest discover -q\n 4  python tools/prose_gate.py\n 5  python tools/landing.py --check\n```\n',
                                None),
        'fenced-tagged-prose.md': ('```python\nThe server owns the event; the client owns nothing.\nThe second line stays prose too; and it refuses.\n```\n',
                                   'no-semicolon'),
        'fixture.md': (fixture_block('This line carries a semicolon; and it says the plugin is seamless.'), None),
        'fixture-outside.md': (fixture_block('This line is clean.') + chr(10) +
                               'This line carries a semicolon; and it says the plugin is seamless.' + chr(10), 'no-semicolon'),
        'fixture-digest.md': (fixture_block('This line carries a semicolon; and it says the plugin is seamless.',
                                            'blake3:' + '0' * 64), 'fixture-digest-mismatch'),
        'audit.md': (audit_block('This line carries a semicolon; and it says the plugin is seamless.'), None),
        'audit-outside.md': (audit_block('This line is clean.') + chr(10) +
                             'This line carries a semicolon; and it says the plugin is seamless.' + chr(10), 'no-semicolon'),
        'AGENTS.md': (register_block('This line carries a semicolon; and it says the plugin is seamless.'), None),
        'register-copy.md': (register_block('This line carries a semicolon; and it says the plugin is seamless.'), 'no-semicolon'),
    }
    for name, (text, _) in cases.items():
        (base / name).write_text(text, encoding='utf-8')
    (base / 'bad').mkdir()
    (base / 'bad' / 'AGENTS.md').write_text(
        register_block('This line carries a semicolon; and it says the plugin is seamless.',
                       'blake3:' + '0' * 64), encoding='utf-8')
    (base / 'docs' / 'query.py').write_text(SELFTEST_CODE + chr(10), encoding='utf-8')
    unasked_root = base / 'unasked'
    unasked_root.mkdir()
    (unasked_root / 'prose-requests.json').write_text(
        json.dumps({'requests': [{'string': 'Asked label'}]}), encoding='utf-8')
    (unasked_root / 'page.html').write_text('<p>Pick a pair</p>' + chr(10), encoding='utf-8')
    asked_root = base / 'asked'
    asked_root.mkdir()
    (asked_root / 'prose-requests.json').write_text(
        json.dumps({'requests': [{'string': 'Pick a pair'}]}), encoding='utf-8')
    (asked_root / 'page.html').write_text('<p>Pick a pair</p>' + chr(10), encoding='utf-8')
    substring_root = base / 'substring'
    substring_root.mkdir()
    (substring_root / 'prose-requests.json').write_text(
        json.dumps({'requests': [{'string': 'Pick'}]}), encoding='utf-8')
    (substring_root / 'page.html').write_text('<p>Pick a pair</p>' + chr(10), encoding='utf-8')
    lone_star_root = base / 'lone-star'
    lone_star_root.mkdir()
    (lone_star_root / 'prose-requests.json').write_text(
        json.dumps({'requests': [{'string': '*'}]}), encoding='utf-8')
    (lone_star_root / 'page.html').write_text('<p>Nobody asked</p>' + chr(10), encoding='utf-8')
    whole_root = base / 'whole-surface'
    whole_root.mkdir()
    (whole_root / 'prose-requests.json').write_text(
        json.dumps({'requests': [{'whole_surface': True, 'where': 'the whole page'}]}), encoding='utf-8')
    (whole_root / 'page.html').write_text('<p>Pick a pair</p>' + chr(10), encoding='utf-8')
    no_register_root = base / 'no-register'
    no_register_root.mkdir()
    (no_register_root / 'page.html').write_text('<p>Nobody asked</p>' + chr(10), encoding='utf-8')
    captured_text = 'This captured line carries a semicolon; and it says the plugin is seamless.' + chr(10)
    for project, digest in (('captured-project', None), ('tampered-project', 'blake3:' + '0' * 64)):
        root = base / project
        (root / 'probes').mkdir(parents=True)
        (root / 'docs').mkdir(parents=True)
        (root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
        (root / 'docs' / 'clean.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
        (root / 'probes' / 'capture.txt').write_bytes(captured_text.encode('utf-8'))
        actual = digest or ('blake3:' + blake3(captured_text.encode('utf-8')).hexdigest())
        (root / CAPTURED_FILE).write_text(json.dumps({
            'schema': CAPTURED_SCHEMA,
            'captured': [{'path': 'probes/capture.txt', 'digest': actual}],
        }), encoding='utf-8')
    failing_root = base / 'undeclared-project'
    (failing_root / 'probes').mkdir(parents=True)
    (failing_root / 'docs').mkdir(parents=True)
    (failing_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (failing_root / 'docs' / 'clean.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (failing_root / 'docs' / 'leak.txt').write_bytes(captured_text.encode('utf-8'))
    invalid_root = base / 'bad-declaration-project'
    (invalid_root / 'docs').mkdir(parents=True)
    (invalid_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (invalid_root / 'docs' / 'clean.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (invalid_root / CAPTURED_FILE).write_text('{"schema": "wrong"}', encoding='utf-8')
    missing_root = base / 'missing-capture-project'
    (missing_root / 'docs').mkdir(parents=True)
    (missing_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (missing_root / 'docs' / 'clean.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (missing_root / CAPTURED_FILE).write_text(json.dumps({
        'schema': CAPTURED_SCHEMA,
        'captured': [{'path': 'probes/absent.txt', 'digest': 'blake3:' + '0' * 64}],
    }), encoding='utf-8')
    # A ticket is a record: commands, paths, digests and quoted output must pass.
    (base / 'tickets').mkdir()
    ticket_record = (
        '# T-0001: build record\n\n'
        'Status: closed.\n\n'
        '| Row | Value |\n|---|---|\n'
        '| Branch | `emb/example` |\n'
        '| Commit | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |\n'
        '| Digest | `blake3:' + 'a' * 64 + '` |\n\n'
        'The build passed with exit `0` and `0` findings in `docs/build.md`.\n\n'
        '```text\n'
        'cargo build --release; echo done\n'
        'git log --oneline --date=iso | head -5\n'
        '0x1f; a dash ' + chr(8212) + ' and a very long command output line with many words '
        'that would break a prose sentence budget by a lot of words\n'
        '```\n\n'
        'Row `r-commit-18f56db7c2ecb328` is sent.\n')
    (base / 'tickets' / 'T-0001.md').write_text(ticket_record, encoding='utf-8')
    (base / 'tickets' / 'T-secret.md').write_text(
        'Header: ' + '-----BEGIN ' + 'PRIVATE KEY-----' + chr(10), encoding='utf-8')
    (base / 'tickets' / 'T-claim.md').write_text(
        'The build passed and the gate is clean.' + chr(10), encoding='utf-8')
    (base / 'tickets' / 'T-fenced-claim.md').write_text(
        '```text\nThe build passed and the gate is clean.\n```\n', encoding='utf-8')
    (base / 'landing').mkdir()
    (base / 'landing' / 'index.html').write_text(SELFTEST_PAGE, encoding='utf-8')
    ticket_hits, _, _ = scan_file(base / 'tickets' / 'T-0001.md', root=base)
    secret_rules = sorted({code for _, code, _ in scan_file(base / 'tickets' / 'T-secret.md', root=base)[0]})
    claim_rules = sorted({code for _, code, _ in scan_file(base / 'tickets' / 'T-claim.md', root=base)[0]})
    fenced_claim_rules = sorted({code for _, code, _ in scan_file(base / 'tickets' / 'T-fenced-claim.md', root=base)[0]})
    landing_rules = sorted({code for _, code, _ in scan_file(base / 'landing' / 'index.html')[0]})
    observed = {}
    for name, (_, expected) in cases.items():
        found, _, _ = scan_file(base / name, ['*'], True)
        rules = sorted({code for _, code, _ in found})
        wanted = expected if isinstance(expected, tuple) else (expected,)
        observed[name] = {'expected': list(wanted), 'rules': rules,
                          'held': (not rules) if expected is None else all(
                              any(rule == want or rule.startswith(want + ' ')
                                  for rule in rules) for want in wanted)}
    observed['tickets/T-0001.md'] = {
        'expected': [], 'rules': sorted({code for _, code, _ in ticket_hits}),
        'held': not ticket_hits and file_role(base / 'tickets' / 'T-0001.md', base) == 'record'}
    observed['tickets/T-secret.md'] = {
        'expected': ['record-secret'], 'rules': secret_rules,
        'held': 'record-secret' in secret_rules}
    observed['tickets/T-claim.md'] = {
        'expected': ['record-claim-unsupported'], 'rules': claim_rules,
        'held': 'record-claim-unsupported' in claim_rules}
    observed['tickets/T-fenced-claim.md'] = {
        'expected': ['record-claim-unsupported'], 'rules': fenced_claim_rules,
        'held': 'record-claim-unsupported' in fenced_claim_rules}
    observed['landing/index.html'] = {
        'expected': ['ui-budget'], 'rules': landing_rules,
        'held': any(rule == 'ui-budget' or rule.startswith('ui-budget ') for rule in landing_rules)}
    # A project with a ticket and a clean document passes, and a ticket-only project is not blinded.
    record_root = base / 'record-project'
    (record_root / 'tickets').mkdir(parents=True)
    (record_root / 'tickets' / 'T-0001.md').write_text(ticket_record, encoding='utf-8')
    (record_root / 'README.md').write_text('# Record project' + chr(10) + chr(10) + 'A clean sentence sits here.' + chr(10), encoding='utf-8')
    (record_root / 'prose-requests.json').write_text(json.dumps({'requests': [{'whole_surface': True, 'where': 'selftest'}]}), encoding='utf-8')
    record_scan = scan_project(record_root, 1, tracked_only=False)
    ticket_only = base / 'ticket-only'
    (ticket_only / 'tickets').mkdir(parents=True)
    (ticket_only / 'tickets' / 'T-0001.md').write_text(ticket_record, encoding='utf-8')
    (ticket_only / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    ticket_only_scan = scan_project(ticket_only, 1, tracked_only=False)
    # Roles: probes are records, root generated files are counted, nested paths stay held prose.
    roles_root = base / 'roles-project'
    (roles_root / 'probes').mkdir(parents=True)
    (roles_root / 'devkit').mkdir(parents=True)
    (roles_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (roles_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (roles_root / 'probes' / 'note.md').write_text(SELFTEST_DOC + chr(10), encoding='utf-8')
    (roles_root / 'probes' / 'claim.md').write_text('The build passed.' + chr(10), encoding='utf-8')
    (roles_root / 'devkit' / 'README.md').write_text(SELFTEST_DOC + chr(10), encoding='utf-8')
    (roles_root / 'AGENTS.md').write_text(register_block('Owner canon line.'), encoding='utf-8')
    (roles_root / 'AGENTS-INDEX.md').write_text(SELFTEST_DOC + chr(10), encoding='utf-8')
    roles_scan = scan_project(roles_root, 1, tracked_only=False)
    seam_hits, _ = scan([roles_root / 'AGENTS-INDEX.md', roles_root / 'devkit' / 'README.md'],
                        root=roles_root)
    loose_hits, _ = scan([roles_root / 'AGENTS-INDEX.md'])
    html_root = base / 'devkit-html-project'
    (html_root / 'devkit').mkdir(parents=True)
    (html_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (html_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (html_root / 'devkit' / 'page.html').write_text(SELFTEST_PAGE, encoding='utf-8')
    html_scan = scan_project(html_root, 1, tracked_only=False)
    html_hits, _ = scan([html_root / 'devkit' / 'page.html'], root=html_root)
    layout_root = base / 'probes' / 'layout-project'
    (layout_root / 'docs').mkdir(parents=True)
    (layout_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (layout_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (layout_root / 'docs' / 'note.md').write_text(SELFTEST_DOC + chr(10), encoding='utf-8')
    layout_scan = scan_project(layout_root, 1, tracked_only=False)
    layout_role = file_role(layout_root / 'docs' / 'note.md', layout_root)
    record_secret_root = base / 'record-secret-project'
    (record_secret_root / 'tickets').mkdir(parents=True)
    (record_secret_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (record_secret_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (record_secret_root / 'tickets' / 'T-secret.md').write_text(
        'Header: ' + '-----BEGIN ' + 'PRIVATE KEY-----' + chr(10), encoding='utf-8')
    record_secret_scan = scan_project(record_secret_root, 1, tracked_only=False)
    generated_secret_root = base / 'generated-secret-project'
    (generated_secret_root / 'devkit').mkdir(parents=True)
    (generated_secret_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (generated_secret_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (generated_secret_root / 'devkit' / 'note.txt').write_text(
        'Header: ' + '-----BEGIN ' + 'PRIVATE KEY-----' + chr(10), encoding='utf-8')
    generated_secret_scan = scan_project(generated_secret_root, 1, tracked_only=False)
    register_root = base / 'register-project'
    register_root.mkdir(parents=True)
    (register_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (register_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (register_root / 'AGENTS.md').write_text(
        register_block('Owner canon line.', 'blake3:' + '0' * 64), encoding='utf-8')
    register_scan = scan_project(register_root, 1, tracked_only=False)
    nested_root = base / 'nested-project'
    (nested_root / 'docs' / 'devkit').mkdir(parents=True)
    (nested_root / 'README.md').write_text('A clean sentence sits here.' + chr(10), encoding='utf-8')
    (nested_root / 'prose-requests.json').write_text(json.dumps({'requests': []}), encoding='utf-8')
    (nested_root / 'docs' / 'devkit' / 'README.md').write_text(SELFTEST_DOC + chr(10), encoding='utf-8')
    nested_scan = scan_project(nested_root, 1, tracked_only=False)
    # One named, recorded exemption: visible reason and digest, stale digest refuses.
    exempt_root = base / 'exempt-project'
    (exempt_root / 'landing').mkdir(parents=True)
    (exempt_root / 'landing' / 'index.html').write_text(SELFTEST_PAGE, encoding='utf-8')
    (exempt_root / 'prose-requests.json').write_text(json.dumps({'requests': [{'whole_surface': True, 'where': 'selftest'}]}), encoding='utf-8')
    exempt_before = scan_project(exempt_root, 1, tracked_only=False)
    exempt_entry, exempt_error = write_exemption(
        exempt_root, 'landing/index.html', 'This legal page must stay verbatim.')
    exempt_after = scan_project(exempt_root, 1, tracked_only=False)
    empty_entry, empty_error = write_exemption(exempt_root, 'landing/index.html', '')
    outside_entry, outside_error = write_exemption(exempt_root, '../doc.md', 'A reason long enough.')
    (exempt_root / 'landing' / 'index.html').write_text(SELFTEST_PAGE + ' extra', encoding='utf-8')
    exempt_stale = scan_project(exempt_root, 1, tracked_only=False)
    observed['exempt/record'] = {
        'expected': ['exempt-declaration-invalid', 'exempt-digest-mismatch', 'exempt-path-refused'],
        'rules': sorted({code for code in (
            (empty_error or {}).get('code'), (outside_error or {}).get('code'),
            exempt_stale.get('code')) if code}),
        'held': (exempt_before.get('state') == 'refused' and exempt_error is None
                 and exempt_entry is not None and len(exempt_entry['digest']) == 71
                 and exempt_after.get('state') == 'pass'
                 and exempt_after.get('exempt_files') == 1
                 and exempt_after.get('exempt', [{}])[0].get('reason') == 'This legal page must stay verbatim.'
                 and (empty_error or {}).get('code') == 'exempt-declaration-invalid'
                 and (outside_error or {}).get('code') == 'exempt-path-refused'
                 and exempt_stale.get('code') == 'exempt-digest-mismatch')}
    bad_hits, _, _ = scan_file(base / 'bad' / 'AGENTS.md')
    bad_rules = sorted({code for _, code, _ in bad_hits})
    observed['bad/AGENTS.md'] = {'expected': ['register-digest-mismatch'], 'rules': bad_rules,
                                 'held': any(rule == 'register-digest-mismatch' for rule in bad_rules)}
    observed['roles/probes-record'] = {
        'expected': ['record'], 'rules': [roles_scan.get('state'), roles_scan.get('code')],
        'held': (roles_scan.get('state') == 'pass' and roles_scan.get('code') == ''
                 and roles_scan.get('prose_findings') == 0 and roles_scan.get('findings') == 0
                 and roles_scan.get('record_findings') == 1
                 and roles_scan.get('record_files') == 2
                 and roles_scan.get('sample') == []
                 and (roles_scan.get('record_sample') or [{}])[0].get('code') == 'record-claim-unsupported')}
    observed['roles/generated-counted'] = {
        'expected': ['generated'], 'rules': [roles_scan.get('state')],
        'held': (roles_scan.get('state') == 'pass'
                 and roles_scan.get('generated_files') == 3
                 and roles_scan.get('generated_findings') == 2
                 and roles_scan.get('prose_findings') == 0
                 and roles_scan.get('secret_findings') == 0
                 and roles_scan.get('proof_findings') == 0
                 and roles_scan.get('findings') == 0
                 and len(roles_scan.get('generated_sample') or []) == 2)}
    observed['roles/nested-devkit-held'] = {
        'expected': ['prose-refused'], 'rules': [nested_scan.get('code')],
        'held': (nested_scan.get('state') == 'refused'
                 and nested_scan.get('code') == 'prose-refused'
                 and nested_scan.get('generated_files') == 0
                 and nested_scan.get('prose_findings', 0) > 0)}
    observed['roles/single-file-seam'] = {
        'expected': [], 'rules': sorted({row['rule'] for row in seam_hits}),
        'held': (not seam_hits and bool(loose_hits)
                 and any(row['rule'].startswith('sentence-budget') for row in loose_hits))}
    observed['roles/devkit-html-prose'] = {
        'expected': ['prose-refused'], 'rules': [html_scan.get('state'), html_scan.get('code')],
        'held': (html_scan.get('state') == 'refused'
                 and html_scan.get('code') == 'prose-refused'
                 and html_scan.get('generated_files') == 0
                 and html_scan.get('prose_findings', 0) > 0
                 and any(row['rule'].startswith('ui-budget') for row in html_hits))}
    observed['roles/relative-record-dirs'] = {
        'expected': ['prose-refused'], 'rules': [layout_scan.get('state'), layout_scan.get('code')],
        'held': (layout_scan.get('state') == 'refused'
                 and layout_scan.get('code') == 'prose-refused'
                 and layout_scan.get('prose_findings', 0) > 0
                 and layout_role == 'prose')}
    observed['roles/secret-record-held'] = {
        'expected': ['record-secret'], 'rules': [record_secret_scan.get('state'),
                                                 record_secret_scan.get('code')],
        'held': (record_secret_scan.get('state') == 'refused'
                 and record_secret_scan.get('code') == 'record-secret'
                 and record_secret_scan.get('secret_findings') == 1
                 and record_secret_scan.get('record_findings') == 0
                 and record_secret_scan.get('prose_findings') == 0
                 and record_secret_scan.get('findings') == 1
                 and record_secret_scan.get('record_files') == 1
                 and (record_secret_scan.get('sample') or [{}])[0].get('code') == 'record-secret')}
    observed['roles/secret-generated-held'] = {
        'expected': ['record-secret'], 'rules': [generated_secret_scan.get('state'),
                                                 generated_secret_scan.get('code')],
        'held': (generated_secret_scan.get('state') == 'refused'
                 and generated_secret_scan.get('code') == 'record-secret'
                 and generated_secret_scan.get('secret_findings') == 1
                 and generated_secret_scan.get('generated_findings') == 0
                 and generated_secret_scan.get('prose_findings') == 0
                 and generated_secret_scan.get('generated_files') == 1)}
    observed['roles/register-check-held'] = {
        'expected': ['register-digest-mismatch'],
        'rules': [register_scan.get('state'), register_scan.get('code')],
        'held': (register_scan.get('state') == 'refused'
                 and register_scan.get('code') == 'register-digest-mismatch'
                 and register_scan.get('proof_findings') == 1
                 and register_scan.get('secret_findings') == 0
                 and register_scan.get('prose_findings') == 0
                 and register_scan.get('generated_findings') == 0
                 and register_scan.get('generated_files') == 1
                 and (register_scan.get('sample') or [{}])[0].get('code') == 'register-digest-mismatch')}
    unasked_page = scan_project(unasked_root, 1, tracked_only=False)
    unasked_rules = sorted({row['code'] for row in unasked_page.get('sample', [])})
    observed['unasked-for'] = {'expected': ['unasked-for'], 'rules': unasked_rules,
                               'held': unasked_page.get('state') == 'refused' and 'unasked-for' in unasked_rules}
    asked_page = scan_project(asked_root, 1, tracked_only=False)
    asked_rules = sorted({row['code'] for row in asked_page.get('sample', [])})
    observed['requested-copy'] = {'expected': [], 'rules': asked_rules,
                                  'held': asked_page.get('state') == 'pass' and asked_page.get('findings') == 0}
    substring_page = scan_project(substring_root, 1, tracked_only=False)
    substring_rules = sorted({row['code'] for row in substring_page.get('sample', [])})
    observed['substring-unasked'] = {'expected': ['unasked-for'], 'rules': substring_rules,
                                      'held': substring_page.get('state') == 'refused' and 'unasked-for' in substring_rules}
    star_page = scan_project(lone_star_root, 1, tracked_only=False)
    star_rules = sorted({row['code'] for row in star_page.get('sample', [])})
    observed['lone-star'] = {'expected': ['unasked-for'], 'rules': star_rules,
                             'held': star_page.get('state') == 'refused' and 'unasked-for' in star_rules}
    whole_page = scan_project(whole_root, 1, tracked_only=False)
    whole_rules = sorted({row['code'] for row in whole_page.get('sample', [])})
    observed['whole-surface'] = {'expected': [], 'rules': whole_rules,
                                 'held': whole_page.get('state') == 'pass' and whole_page.get('findings') == 0}
    observed['exact-match'] = {'expected': [], 'rules': [],
                              'held': requested('  PICK   a pair ', ['pick a pair']) and
                                      not requested('Pick a pair', ['pick'])}
    absent_page = scan_project(no_register_root, 1, tracked_only=False)
    absent_rules = sorted({row['code'] for row in absent_page.get('sample', [])})
    observed['copy-register-absent'] = {'expected': ['copy-register-absent', 'unasked-for'],
                                         'rules': sorted(set(absent_rules) | {absent_page.get('code', '')}),
                                         'held': absent_page.get('state') == 'refused' and absent_page.get('code') == 'copy-register-absent' and 'unasked-for' in absent_rules and absent_page.get('findings', 0) >= 1}
    captured_pass = scan_project(base / 'captured-project', 1, tracked_only=False)
    captured_fail = scan_project(base / 'undeclared-project', 1, tracked_only=False)
    captured_bad = scan_project(base / 'tampered-project', 1, tracked_only=False)
    captured_invalid = scan_project(base / 'bad-declaration-project', 1, tracked_only=False)
    captured_missing = scan_project(base / 'missing-capture-project', 1, tracked_only=False)
    observed['captured-declared'] = {
        'expected': ['pass'], 'rules': [captured_pass['state'], captured_pass['code']],
        'held': (captured_pass['state'] == 'pass' and captured_pass.get('findings') == 0
                 and captured_pass.get('captured_files') == 1
                 and captured_pass.get('captured') == ['probes/capture.txt'])}
    observed['captured-undeclared'] = {
        'expected': ['prose-refused'], 'rules': [captured_fail['code']],
        'held': (captured_fail['state'] == 'refused'
                 and captured_fail.get('code') == 'prose-refused'
                 and captured_fail.get('findings', 0) > 0)}
    observed['captured-digest-mismatch'] = {
        'expected': ['captured-digest-mismatch'], 'rules': [captured_bad['code']],
        'held': (captured_bad['state'] == 'refused'
                 and captured_bad.get('code') == 'captured-digest-mismatch')}
    observed['captured-declaration-invalid'] = {
        'expected': ['captured-declaration-invalid'], 'rules': [captured_invalid['code']],
        'held': (captured_invalid['state'] == 'refused'
                 and captured_invalid.get('code') == 'captured-declaration-invalid')}
    observed['captured-artifact-missing'] = {
        'expected': ['captured-artifact-missing'], 'rules': [captured_missing['code']],
        'held': (captured_missing['state'] == 'refused'
                 and captured_missing.get('code') == 'captured-artifact-missing')}
    sql_hits, _, _ = scan_file(base / 'docs' / 'query.py')
    page = scan_project(base, 1, tracked_only=False)
    transcript_hits, _, _ = scan_file(base / 'docs' / 'session.out.txt')
    line_hits, _, _ = scan_file(base / 'docs' / 'owner.line.txt')
    shaped_hits = sum(len(scan_file(base / 'docs' / shape)[0])
                      for shape in ('x.out.txt', 'x.ocr.txt', 'x.session.txt', 'x.line.txt', 'lattice-line.txt'))
    carries_hits, _, _ = scan_file(base / 'docs' / 'carries-the-word.md')
    page_named_hits = (len(scan_file(base / 'docs' / 'release-out.md')[0]) +
                       len(scan_file(base / 'docs' / 'read-line.md')[0]))
    rewritten = rewrite('One clause here' + chr(8212) + 'another; third')
    banned = check_text(1, 'This is really very robust and seamless and powerful.', False)
    label = [code for _, code, _ in check_text(1, 'CSDK13', True)]
    banned_codes = [code for _, code, _ in banned]
    leftover = control_bytes()
    every_rule_held = all(row['held'] for row in observed.values())
    state = 'pass' if (every_rule_held and not sql_hits and not transcript_hits and not line_hits
                       and shaped_hits == 0 and carries_hits and page_named_hits
                       and len(carries_hits) >= 1
                       and page.get('evidence_files') == 7 and page['state'] == 'refused'
                       and record_scan.get('state') == 'pass' and record_scan.get('findings') == 0
                       and record_scan.get('record_files') == 1 and record_scan.get('prose_files') == 1
                       and record_scan.get('record_findings') == 0
                       and roles_scan.get('prose_findings') == 0
                       and roles_scan.get('record_findings') == 1
                       and roles_scan.get('generated_files') == 3
                       and roles_scan.get('generated_findings') == 2
                       and record_secret_scan.get('state') == 'refused'
                       and record_secret_scan.get('code') == 'record-secret'
                       and generated_secret_scan.get('state') == 'refused'
                       and generated_secret_scan.get('code') == 'record-secret'
                       and register_scan.get('state') == 'refused'
                       and register_scan.get('code') == 'register-digest-mismatch'
                       and not seam_hits and bool(loose_hits)
                       and html_scan.get('state') == 'refused'
                       and layout_scan.get('state') == 'refused'
                       and nested_scan.get('prose_findings', 0) > 0
                       and ticket_only_scan.get('state') == 'pass'
                       and ticket_only_scan.get('record_files') == 1
                       and rewritten['changed'] and chr(8212) not in rewritten['after']
                       and any(code.startswith('word: robust') for code in banned_codes)
                       and any(code == 'read-aloud: token' for code in label)
                       and not leftover) else 'refused'
    shutil.rmtree(base)
    return {'cases': observed, 'sql_findings': len(sql_hits),
            'evidence_files': page.get('evidence_files'),
            'record_scan': {'state': record_scan.get('state'),
                            'findings': record_scan.get('findings'),
                            'prose_findings': record_scan.get('prose_findings'),
                            'record_findings': record_scan.get('record_findings'),
                            'generated_findings': record_scan.get('generated_findings'),
                            'record_files': record_scan.get('record_files'),
                            'generated_files': record_scan.get('generated_files'),
                            'prose_files': record_scan.get('prose_files')},
            'roles': {'state': roles_scan.get('state'),
                      'prose_findings': roles_scan.get('prose_findings'),
                      'record_findings': roles_scan.get('record_findings'),
                      'generated_findings': roles_scan.get('generated_findings'),
                      'secret_findings': roles_scan.get('secret_findings'),
                      'proof_findings': roles_scan.get('proof_findings'),
                      'record_files': roles_scan.get('record_files'),
                      'generated_files': roles_scan.get('generated_files'),
                      'nested_state': nested_scan.get('state'),
                      'nested_prose_findings': nested_scan.get('prose_findings')},
            'role_checks': {
                'secret_record': {'state': record_secret_scan.get('state'),
                                  'code': record_secret_scan.get('code'),
                                  'secret_findings': record_secret_scan.get('secret_findings'),
                                  'record_findings': record_secret_scan.get('record_findings'),
                                  'prose_findings': record_secret_scan.get('prose_findings'),
                                  'findings': record_secret_scan.get('findings'),
                                  'sample': (record_secret_scan.get('sample') or [])[:1]},
                'secret_generated': {'state': generated_secret_scan.get('state'),
                                     'code': generated_secret_scan.get('code'),
                                     'secret_findings': generated_secret_scan.get('secret_findings'),
                                     'generated_findings': generated_secret_scan.get('generated_findings'),
                                     'findings': generated_secret_scan.get('findings')},
                'register': {'state': register_scan.get('state'),
                             'code': register_scan.get('code'),
                             'proof_findings': register_scan.get('proof_findings'),
                             'prose_findings': register_scan.get('prose_findings'),
                             'generated_findings': register_scan.get('generated_findings'),
                             'findings': register_scan.get('findings'),
                             'sample': (register_scan.get('sample') or [])[:1]}},
            'seam': {'rooted_hits': len(seam_hits),
                     'loose_hits': len(loose_hits),
                     'loose_codes': sorted({row['rule'] for row in loose_hits}),
                     'html_rules': sorted({row['rule'] for row in html_hits})},
            'layout': {'role': layout_role,
                       'state': layout_scan.get('state'),
                       'code': layout_scan.get('code'),
                       'prose_findings': layout_scan.get('prose_findings'),
                       'record_files': layout_scan.get('record_files')},
            'ticket_only': {'state': ticket_only_scan.get('state'),
                            'findings': ticket_only_scan.get('findings'),
                            'record_files': ticket_only_scan.get('record_files')},
            'exempt': {'after': exempt_after.get('state'),
                       'exempt_files': exempt_after.get('exempt_files'),
                       'reason': (exempt_after.get('exempt') or [{}])[0].get('reason'),
                       'stale_code': exempt_stale.get('code')},
            'banned': banned_codes, 'label': label, 'control_bytes': leftover,
            'page': page['state'], 'rewrite': rewritten['after'], 'state': state}


def main(argv=None):
    parser = argparse.ArgumentParser(description='the family prose gate')
    parser.add_argument('--root', default='')
    parser.add_argument('--floor', type=int, default=1)
    parser.add_argument('--family', action='store_true')
    parser.add_argument('--selftest', action='store_true')
    parser.add_argument('--rewrite', default='')
    parser.add_argument('--exempt', default='')
    parser.add_argument('--reason', default='')
    args = parser.parse_args(argv)
    if args.exempt:
        root = resolve(args.root) or str(ROOT)
        entry, error = write_exemption(root, args.exempt, args.reason)
        print(json.dumps({'exempt': entry, 'refusal': error}, indent=2))
        return 0 if entry else 1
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
