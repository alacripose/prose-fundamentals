# T-PROSE-0010: quote surface and code-reading fences

Status: open. Opened 2027-01-02 by Celandine (she and her) on Buffy instruction.
Project: prose-fundamentals.
Branch: `prose-0010-quote-surface`. Base: `origin/main` `6082c09268e6eca90dd32fd4e923f7981539947a`.

## One: instruction and scope

Buffy is an orchestrating civilian, not Ala. This ticket records Buffy's instruction of 2027-01-02. No line here is Ala's words.

Buffy gave the family quote rule. A quotation is evidence and stays verbatim, with its source named. It is never rewritten to pass a style rule. Where a document says a quote appears, the quote appears. The gate needs a quote surface for that rule. The fence rule also needs to judge code by content, not by tag. Record claim checks must read fenced prose like the rest of the gate.

## Two: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-PROSE-0010`, `prose-fundamentals` |
| 2. Owner instruction | Buffy instruction of 2027-01-02 on quote evidence, fences and record claims |
| 3. Governing clause | `development_contract.md` rev 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`; clauses 9, 16, 17, 39, 46 |
| 4. Exact objective | add a marked, attributed quote surface exempt from style rules; make `fence_is_code` judge content rather than tag; make `record_claim_findings` read fenced prose; add selftests for each; update the rule record and README; run selftest; open an issue and pull request |
| 5. Authorized roots | `F:/Documents/prose-fundamentals`, `F:/Documents/systems_orchestration_manager` (read for the office gate runs) |

## Three: what changed

`tools/family_prose_gate.py` now holds a quote surface. A blockquote with a line `<!-- quote: SOURCE -->` directly above it is evidence and is skipped by the style rules. An unmarked blockquote holds `quote-unmarked`. A marker with no source holds `quote-unattributed`.

`fence_is_code` no longer trusts an info tag. A prose paragraph tagged `sh` or `python` stays prose. A block is code only when all its lines read as commands or listings, or enough lines carry code shape. One command word among prose lines does not skip the block.

`record_claim_findings` now parses fences and skips only code fences. A claim inside a fenced prose block counts as `record-claim-unsupported`, like a claim in body text.

`fundamentals.json` gains the `quote-surface` rule. `README.md` states the quote surface and the stricter fence rule.

## Four: selftest

`python tools/family_prose_gate.py --selftest` exits 0 with `state: pass`.

- `quote.md` holds no rules. Its marked quote carries a semicolon.
- `quote-unmarked.md` holds `quote-unmarked`.
- `quote-unattributed.md` holds `quote-unattributed`.
- `fenced-python-prose.md` holds `no-semicolon`. The prose paragraph is tagged `python`.
- `fenced-command-word.md` holds `no-semicolon`. One lowercase command word does not skip its prose block.
- `fenced-command.md` and `fenced-command-plain.md` hold no rules.
- `tickets/T-fenced-claim.md` holds `record-claim-unsupported` inside a fenced block.
- All existing selftest cases still pass.

## Five: scope

This branch edits the gate, its selftest, the rule record, the README and this ticket. It does not touch the office branch or its docs. No paid job and no CI job ran.
