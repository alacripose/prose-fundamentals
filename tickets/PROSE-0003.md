# PROSE-0003: Record the prose checkout pin in the sibling repo

Status: closed.

## One: identity

This ticket covers the `prose-fundamentals` project.

## Two: owner instruction

Buffy directed Wick to land the `PROSE-0002` pin note through a sibling ticket and pull request. Keep the checkout detached at `77476e696bc6bdc3ec25877cd39534a2220542c2`. Do not land the local README edit without its own ticket and gate.

## Three: record

| Item | Value |
| --- | --- |
| Ticket | `PROSE-0003` |
| Project | `prose-fundamentals` |
| Checkout pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Gate findings | `0` at pin `77476e69` on `tickets/PROSE-0002.md` and `tickets/PROSE-0003.md` |
| Office ticket | `T-BUFFY-0086` |
| Office pull request | `#248`, merge `fc2084757083a14c951bac2ffe797967573ec993` |
| README backup | `probes/T-BUFFY-0086/preserved-prose-fundamentals/README.md` and `README.local.patch` in the office root |
| Branch | `prose-0003-pin-note` |
| Worktree | `lives/wick/prose-pin-note-0003` |
| Base | `77476e696bc6bdc3ec25877cd39534a2220542c2` |

## Four: result

This pull request carries the refreshed `tickets/PROSE-0002.md` note and this ticket. The note names pin `77476e69`, gate sha256 `14b81541`, office ticket `T-BUFFY-0086`, and office pull request `#248` merge `fc208475`. The local checkout stays detached at `77476e696bc6bdc3ec25877cd39534a2220542c2`. The local README edit stays backed up and unlanded.
