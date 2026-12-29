# prose-fundamentals

The family prose gate of record. One rule set, one detector, every project.

`tools/family_prose_gate.py` is the gate. It holds the owner decisions of 2026-12-01 and the
named refusals (`prose-refused`, `gate-blinded`, `project-unreached`, `no-prose-surface`).

The rules are not restated per project. A project that checks prose does not carry a copy of
this file. It names **one revision** of this repository, fetches that revision in its own CI,
and checks the fetched file against the digest it recorded:

```yaml
- name: prose gate
  run: |
    curl -fsSL -o tools/cua_devkit/family_prose_gate.py \
      https://raw.githubusercontent.com/alacripose/prose-fundamentals/<SHA>/tools/family_prose_gate.py
    echo "<sha256>  tools/cua_devkit/family_prose_gate.py" | sha256sum -c -
```

A fetch that fails, or a file whose digest differs, is a refused gate. It is never a skipped
gate: the caller's own prose register reports `prose-checker-absent` and refuses.

The same file is read on the owner's machine from the family folder, so the rules run the same
way in both places. To change the rule set, change it here, push, and update the pinned revision
in the projects that call it.

`fundamentals.json` records the rule set. `tools/account.py` reads a project's prose surface.

## Declared captured artifacts

A project may declare captured artifacts in `prose-captured.json` at its root.
The schema is `prose-fundamentals.captured/1`.
Each entry names one exact repository-relative `path` and a `blake3:` digest.
A matching declared artifact leaves the prose surface.
The result reports excludes in `captured` and `captured_files`.
An undeclared file stays on the prose surface.
A malformed declaration, unsafe path, missing file or digest mismatch refuses by name.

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

- Files under `tickets/`, `journals/`, `logs/` and `evidence/` directories.
- Command output files ending in `.out`, `.out.txt`, `.ocr.txt`, `.session.txt`, `.line.txt`, `.log`, `.jsonl` and `.claim`.

A page is never a record, whatever directory holds it.

## Record check

A record is data, not prose. The prose style budgets do not apply to a record. The record check refuses two things by name:

- `record-secret`: a secret pattern such as a private key, token, API key or password assignment.
- `record-claim-unsupported`: a claim word such as passed, verified, proven, held, matched or clean with no evidence beside it. Evidence means a digest, hash, exit code, path, commit, row id or backticked value. It also means an evidence word on the same line or the next non-empty line.

A clean record passes with zero findings. Result fields `record_files`, `prose_files`, `exempt_files` and `exempt` show what the gate read.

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

## Tests

`python tools/family_prose_gate.py --selftest` runs the planted cases. It proves a ticket full of commands passes and a weak landing page fails.

It also proves record secrets fail, unsupported claims fail and a stale exemption fails. The existing planted prose cases must still hold.
