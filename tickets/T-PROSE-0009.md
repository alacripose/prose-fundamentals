# T-PROSE-0009: scan fenced prose and skip only fenced code

Status: open. Opened 2027-01-02 by Celandine (she and her) on Buffy instruction.
Project: prose-fundamentals.
Branch: `prose-0009-fenced-prose`. Base: `origin/main` `71c83483b03064736caa6d6ae37b8eb617c08311`.

## One: instruction and scope

Buffy is an orchestrating civilian, not Ala. This ticket records Buffy's instruction of 2027-01-02. No line here is Ala's words.

Wick found that the office prose branch passed the gate partly by moving prose into fenced blocks. Buffy set the fence rule for the family: a fenced block is skipped only when it is code. A fenced block whose text is sentences is prose. The gate must count, hold and rewrite it like body text. This change makes the gate agree, on its own branch and ticket in `prose-fundamentals`.

## Two: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-PROSE-0009`, `prose-fundamentals` |
| 2. Owner instruction | Buffy instruction of 2027-01-02 on fenced prose in the family gate |
| 3. Governing clause | `development_contract.md` rev 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`; clauses 9, 16, 17, 39, 46 |
| 4. Exact objective | make `markdown_lines` scan fenced prose as body text and skip fenced code, commands and file listings; add selftests for a fenced sentence that refuses and a fenced command that does not; update the rule record and README; run selftest; open an issue and pull request |
| 5. Authorized roots | `F:/Documents/prose-fundamentals`, `F:/Documents/systems_orchestration_manager` (read for the office gate runs) |

## Three: what changed

`tools/family_prose_gate.py` now collects each fenced block and calls `fence_is_code`. A block is code when its info string names a code language, when its lines are commands or a path listing, or when its plain content has code shape. A code block is skipped. Every other fenced block goes through the same markdown line feed as body text, with its original line numbers.

The old behavior skipped every fenced block. That hid sentences that the writer moved into a fence. The new behavior counts, holds and rewrites them like body text.

`fundamentals.json` gains the `fenced-prose` rule. `README.md` states the same rule.

## Four: selftest

`python tools/family_prose_gate.py --selftest` exits 0 with `state: pass`.

- `fenced-sentence.md` holds `no-semicolon` and refuses. The sentence sits in a `text` fence and contains a semicolon.
- `fenced-command.md` holds no rules. The command sits in a `sh` fence.
- `fenced-command-plain.md` holds no rules. An untagged fence with a command line is also skipped.
- All existing selftest cases still pass.

## Five: scope

This branch edits the gate, its selftest, the rule record, the README and this ticket. It does not touch the office branch or its docs. No paid job and no CI job ran.
