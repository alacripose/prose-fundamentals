# PROSE-0002: align the prose checkout to the CI pin

Status: closed.

## One: identity

This ticket covers the `prose-fundamentals` project.

## Two: owner instruction

Buffy instructed Tamsin to align the local `F:/Documents/prose-fundamentals` checkout to the CI pin. Buffy is an orchestrating civilian, not Ala. Do not change any gate rule.

Buffy instruction, verbatim:

```
Align the local `F:/Documents/prose-fundamentals` checkout to the CI pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. That is a change in the prose-fundamentals repository, so it needs its own devkit ticket and GitHub issue there, quoting this instruction, on its own branch and worktree. Do not change any gate rule; only bring the checkout to the already pinned commit. Then prove a normal pre-commit run outside the worktree uses that pinned checker and no `prose-pin-mismatch` remains.
```

## Three: contract quote

The contract is `development_contract.md`, rev 1.2. Read it whole through the door.

```
development_contract.md, rev 1.2
blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, 1966 lines.
Clause 9: "All project development and project-state inspection must use the approved family devkit."
The chain is "Owner authority to project ticket to signed devkit call to attested CUA driver to operation to receipt to artifact verification."
Clause 11: "Project reads are not exempt from the devkit requirement."
Clause 16: "The ticket must be created before the corresponding branch and pull request."
Clause 17: ticket minimum contents include authorized repositories and workspace roots.
Clause 20: "Direct commits, merges, releases, or deployment operations are permitted only when the ticket grants the relevant capability and the applicable Owner approval has been recorded."
Clause 46: "A project-state statement contradicted by the authoritative sweep or source must be withdrawn and corrected."
Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."
```

## Four: objective

Check out the CI pin in the prose checkout. Prove a normal pre-commit run uses the pinned checker.

## Five: window

| Item | Value |
|---|---|
| Ticket ID and project | PROSE-0002, `F:/Documents/prose-fundamentals` |
| Owner instruction | Buffy instruction recorded above. |
| Governing clause | `development_contract.md` rev 1.2, digest above. |
| Exact objective | Align the local prose checkout to the CI pin. |
| Item 5 authorized roots | `F:/Documents/prose-fundamentals` |
| Item 6 permitted tools | read, write, prove-write, ticket, issue, worktree, commit, push, run |
| Item 7 source material | `README.md, fundamentals.json, tools/family_prose_gate.py` |
| Branch | fix/prose-checkout-ci-pin |
| Worktree | lives/tamsin/prose-pin-tree |
| Base | 3de8be73c521526792cc28bd4ebb726b8dbbe13e |
| Linked issue | Issue 8: `https://github.com/alacripose/prose-fundamentals/issues/8` |

## Six: acceptance

The checkout names the pinned commit. The gate file keeps the pinned bytes. The branch carries this ticket.

The branch starts from the CI pin. Push the branch through the door. Prove a clean pre-commit run outside the worktree.

## Seven: result

This ticket records the checkout alignment. GitHub issue 8 records the request.

```
Main checkout: detached at 3de8be73c521526792cc28bd4ebb726b8dbbe13e.
Gate sha256 before: a65a39434d3f9d7b99e01d42c3e36333817ce898fec1bd91a2592f8226ed4d58.
Gate sha256 after: 9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921.
Pinned checker report: pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e, sha256 9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921, findings 0, state pass.
```

## Eight: pin refresh on 2027-01-01

Buffy directed Wick to refresh the sibling checkout to pin `77476e696bc6bdc3ec25877cd39534a2220542c2`. The checkout sits detached at that commit. The gate sha256 is `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7`.

The office ticket is `T-BUFFY-0086`. The office pull request is `#248` with merge `fc2084757083a14c951bac2ffe797967573ec993`.

I kept the local README edit `Two machine rule` at `probes/T-BUFFY-0086/preserved-prose-fundamentals/README.md` and `probes/T-BUFFY-0086/preserved-prose-fundamentals/README.local.patch`. Do not land that edit without its own ticket and the gate.
