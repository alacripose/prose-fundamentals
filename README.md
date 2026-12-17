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

## Full deterministic scan

The gate walks every candidate file in sorted path order and reads the whole
declared surface. There is no per-project file count cap and no file size skip.
The selftest proves that a shuffled directory order yields the same result and
that a tree beyond 400 files is scanned in full.
