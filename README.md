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
