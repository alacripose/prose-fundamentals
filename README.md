# prose-fundamentals

The family prose gate of record. One rule set, one detector, every project.

`tools/family_prose_gate.py` is the gate. It holds the owner decisions of December 1 and the
named refusals (`prose-refused`, `gate-blinded`, `project-unreached`, `no-prose-surface`).

The rules live here, not in each project. A project that checks prose names **one revision** of
this repository. In its own CI, it fetches that revision and checks its recorded digest:

```yaml
- name: prose gate
  run: |
    curl -fsSL -o tools/cua_devkit/family_prose_gate.py \
      https://raw.githubusercontent.com/alacripose/prose-fundamentals/<SHA>/tools/family_prose_gate.py
    echo "<sha256>  tools/cua_devkit/family_prose_gate.py" | sha256sum -c -
```

A fetch that fails, or a file whose digest differs, is a refused gate. It is never a skipped
gate: the caller's own prose register reports `prose-checker-absent` and refuses.

Both machines read the same file from the family folder, so the rules run the same way. To
change the rule set, edit this file and push, then update each project's pin.

`fundamentals.json` records the rule set. `tools/account.py` reads a project's prose surface.

## Declared captured artifacts

A project may declare captured artifacts in `prose-captured.json` at its root. The schema is `prose-fundamentals.captured/1`. Each entry names one exact repository-relative `path` and a `blake3:` digest.

A matching declared artifact leaves the prose surface. The result reports excludes in `captured` and `captured_files`.

An undeclared file stays on the prose surface. A malformed declaration, unsafe path, missing file or digest mismatch refuses by name.

```json
{
  "schema": "prose-fundamentals.captured/1",
  "captured": [
    {"path": "probes/capture.txt", "digest": "blake3:64-hex"}
  ]
}
```

## Scope rule

The gate judges prose pages and prose documents. It reads landing pages, build, status, FAQ, README, posts and docs files. It also reads declared copy files.

The existing prose rules and findings for those files do not change.

The gate treats these files as records:

- Files under `tickets/`, `journals/`, `logs/`, `evidence/` and `probes/` directories.
- Command output files ending in `.out`, `.out.txt`, `.ocr.txt`, `.session.txt`, `.line.txt`, `.log`, `.jsonl` and `.claim`.

A page is never a record, whatever directory holds it.

## Generated or pinned output

Root `devkit/` paths and the root files `AGENTS.md` and `AGENTS-INDEX.md` have the role `generated`.
Generated files count in `generated_files` and `generated_findings`. They do not enter held `prose_findings`.

Root `AGENTS.md` keeps its register digest self-check. A generated proof refuses with its finding code, such as `register-digest-mismatch`.

A proof finding includes a stale or lost register digest, fixture digest or audit digest. Proof findings hold in `proof_findings` and show in `sample`.

The generated role stops prose counting and stops no other check.

Generated prose style findings count in `generated_findings` and show in `generated_sample`. They never hold.

A nested `devkit/` directory and a nested `AGENTS.md` stay on the prose surface. A `.html` or `.htm` page stays held as prose.

## Record check

A record is data, not prose. The prose style budgets do not apply to a record. The record check has two kinds:

- `record-secret`: a secret pattern such as a private key, token, API key or password assignment. It holds and refuses in any role and in any file.
- `record-claim-unsupported`: a claim word such as passed, verified, proven, held, matched or clean with no evidence beside it. Evidence means a digest, hash, exit code, path, commit, row id or backticked value. It also means an evidence word on the same line or the next non-empty line.
- `record-claim-unsupported` counts and never holds.

A clean record passes with zero findings. Result fields `record_files`, `generated_files`, `prose_files`, `exempt_files` and `exempt` show what the gate read.

Record claim findings stay visible in `record_findings` and `record_sample`. They never inflate the held prose number. The held prose number is `prose_findings`.

Secret findings stay in `secret_findings`. Proof findings stay in `proof_findings`.

`held_findings` and `findings` total the held categories: `prose_findings`, `secret_findings` and `proof_findings`. Only held findings set `state` and `code`.

A secret sets `code: record-secret`. Held prose sets `code: prose-refused`. A generated proof sets its finding code.

Every report prints held and counted numbers side by side: `held_findings`, `prose_findings`, `secret_findings`, `proof_findings`, `record_findings` and `generated_findings`.

## Recorded exemption

`prose-exempt.json` at the project root is the only named bypass. The schema is `prose-fundamentals.exempt/1`. Each entry carries the relative `path`, a `reason` of at least 8 characters, and the exact BLAKE3 `digest`.

The gate reports every exemption in `exempt` and `exempt_files`. A stale digest refuses `exempt-digest-mismatch`. A malformed entry refuses `exempt-declaration-invalid`.

A path outside the project refuses `exempt-path-refused`. A missing file refuses `exempt-file-missing`.

Write one entry from the command line:

```text
python tools/family_prose_gate.py --root <project> --exempt <relative-path> --reason "<why>"
```

Example declaration:

```json
{
  "schema": "prose-fundamentals.exempt/1",
  "exempt": [
    {"path": "landing/index.html", "reason": "This page must stay verbatim.", "digest": "blake3:64-hex"}
  ]
}
```

## Fenced text

Fenced prose is never code. The gate keeps the info tag and uses it before any content guess.

A fence whose tag is a real language or command tag is code. The tags are `python`, `js`, `c`, `sh`, `json` and the rest of `FENCE_CODE_LANGS`. A tagged block whose content is prose-shaped stays prose.

An untagged fence that opens with a command is a command and its output. A block of file listings or code shape is also code. One command word among prose lines does not make the block code.

The gate scans, holds and counts every other fenced block like body text.

Record claim checks read fenced prose the same way. Nothing may move prose into a fence to leave the count.

## Quote surface

A quotation is evidence and stays verbatim, with its source named. A blockquote sits on the quote surface when the line above it is `<!-- quote: SOURCE -->`. The quote surface is exempt from the style rules.

A blockquote without its marker is `quote-unmarked`. A marker without a source is `quote-unattributed`.

## Tests

`python tools/family_prose_gate.py --selftest` runs the planted cases. It proves a ticket full of commands passes and a weak landing page fails.

It proves a fenced sentence refuses and a fenced command does not. It proves a prose paragraph tagged `python` refuses. It proves one command word does not skip a prose block.

It proves four real code shapes hold no rules. One is a `c` block with no keyword. The others are a `c` comment block, an untagged command with output, and a tagged `sh` script.

It proves a record claim inside a fence counts. It proves a marked quote is exempt. It proves an unmarked quote refuses `quote-unmarked`, and a source-free quote refuses `quote-unattributed`.

It also proves record secrets fail and count as held. It proves unsupported claims count and never hold. It proves a stale exemption fails.

It proves a secret in a record file refuses `record-secret`. It proves a secret in a generated file refuses `record-secret`.

It proves root `AGENTS.md` keeps its register digest self-check. It refuses `register-digest-mismatch` on a stale digest.

It proves `probes/` files count as records. It proves root generated style findings count without holding prose.

It proves nested `devkit/` paths stay held as prose. It proves a root `devkit/` `.html` page stays held as prose. It refuses `ui-budget`.

It proves the single-file `scan` seam takes the project root. It holds generated style findings out of its hits.

It proves record directories use the project-relative path. A parent folder named `probes` does not turn a document into a record.
The existing planted prose cases must still hold.
