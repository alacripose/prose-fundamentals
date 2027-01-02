# T-PROSE-0011: keep the fence tag and judge real documents

Status: open. Opened 2027-01-02 by Celandine (she and her) on Buffy instruction.
Project: prose-fundamentals.
Branch: `prose-0011-tagged-fences`. Base: merged main `d4f53f1e4cacf4d305926b6fb5eb084e781d3850`.

## One: instruction and scope

Buffy is an orchestrating civilian, not Ala. This ticket records Buffy's instruction of 2027-01-02. No line here is Ala's words.

Wick merged gate PR #23 at `d4f53f1e4cacf4d305926b6fb5eb084e781d3850` and ran it on the office branch. The gate reported 29 false findings in four unchanged code blocks. `fence_is_code` threw away the info tag and guessed from content. Selftests used a one-line command, so they never met a multi-line command with output, a C block with no keyword, or a comment block.

## Two: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-PROSE-0011`, `prose-fundamentals` |
| 2. Owner instruction | Buffy instruction of 2027-01-02 on fence tag evidence and four real office files |
| 3. Governing clause | `development_contract.md` rev 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`; clauses 9, 16, 17, 39, 46 |
| 4. Exact objective | keep tag evidence and use it before any guess in `fence_is_code`; treat a real language or command tag as code; treat an untagged command plus output as code; read only prose-shaped content as prose; add selftest cases for the four shapes and for prose in a tagged fence; run `--selftest` and the gate over the four real office files; open an issue and pull request |
| 5. Authorized roots | `F:/Documents/prose-fundamentals`, `F:/Documents/systems_orchestration_manager` (read for the office gate runs) |

## Three: what changed

`tools/family_prose_gate.py` keeps the fence info tag and uses it first.

- A tag in `FENCE_CODE_LANGS` marks the block as code. A tagged block whose lines read as prose sentences stays prose.
- An untagged fence that opens with a command is a command and its output.
- `fence_line_code` names comment, shebang, listing, command, numbered script, code punctuation and call shape.
- `fence_line_prose` names prose sentence shape.
- `fence_is_code` returns code for the four real office shapes, and still returns prose for a prose paragraph tagged `python` or `sh`.

The README and `fundamentals.json` state the tag-first rule.

## Four: selftest

`python tools/family_prose_gate.py --selftest` exits 0 with `state: pass`.

New cases:

- `fenced-c-code.md` holds no rules. A `c` block with no keyword.
- `fenced-c-comment.md` holds no rules. Two `c` comment lines.
- `fenced-untagged-command-output.md` holds no rules. A `$ git log` and `$ git blame` block with its output.
- `fenced-sh-script.md` holds no rules. A numbered `sh` script block.
- `fenced-tagged-prose.md` holds `no-semicolon`. Prose inside a `python` fence stays prose.
- `fenced-python-prose.md` and `fenced-command-word.md` still hold `no-semicolon`.

The four code cases read as prose under the reverted `fence_is_code` and come out as code with this fix.

## Five: real office files

The gate runs over the four unchanged office files that gave the 29 false findings:

- `docs/audits/2026-12-11-utterance-drops.md`: 17 findings to 0 in its four `c` blocks.
- `docs/audits/2026-12-11-register-loss.md`: 7 findings to 0 in its untagged command and output block.
- `docs/audits/2026-12-11-prose-hook-debian-and-register.md`: 3 findings to 0 in its `sh` block.
- `docs/audits/2026-12-11-civilian-name-denial.md`: 2 findings to 0 in its `c` comment blocks.

Findings inside fences are zero. Real prose findings outside those fences remain for the office piece.

## Six: scope

This branch edits the gate, its selftest, the rule record, the README and this ticket. It does not touch the office branch or its docs. No paid job and no CI job ran.
