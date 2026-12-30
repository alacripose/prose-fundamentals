# Verification signup and the tools rule

## Signup experience

Deadlock modders who publish VPK files can sign up for a verified account. A verified artist holds a verified account on the decentralized store. That account carries identity proof, a portfolio, licence terms and the signed mark.

The signup form asks for legal name, verified email, password and an 18 or older attestation. The person accepts these terms and the store terms and consents to identity processing and mark publication. The store records the signed consent and logs each revision.

The store protects passwords with a modern hash. The store keeps identity proof away from public addoninfo files. The verified artist account signs each mod record, and the store countersigns the record.

The first demo lists Ala's public Deadlock mods with the shokado family frontend.

## Tools rule

The family allows code tools such as Deadlock Model Forge. Code tools do not generate models or textures in place of a licensed model or a verified artist. The family bans an asset generated solely by prompting a model provider.

An AI writer may check or edit only an asset a person builds. The maker account names the person responsible for each asset. The tools used field names each tool with version.

The AI use field states `none` or `check-edit-human-asset`. A false statement in those fields is a false claim. Every mod VPK carries a signed `verified_addoninfo` file.

A VPK without that file is not verified.

## Source for each rule sentence

| Rule sentence | Contract section | Contract line |
| --- | --- | --- |
| Deadlock modders who publish VPK files can sign up for a verified account. | Sections 1, 4 and 5, lines 17, 90 and 100 | "The signer is the end user who publishes VPK files." |
| A verified artist holds a verified account on the decentralized store. | Section 5, line 98 | "A verified artist holds a verified account on the decentralized store." |
| That account carries identity proof, a portfolio, licence terms and the signed mark. | Section 5, line 98 | "The account carries identity proof, a portfolio, licence terms and the signed verified mark." |
| The signup form asks for legal name, verified email, password and an 18 or older attestation. | Section 5, line 100 | "The signup form asks for legal name, verified email, password and an 18 or older attestation." |
| The person accepts these terms and the store terms and consents to identity processing and mark publication. | Section 5, line 100 | "The form asks for acceptance of these terms and the store terms." |
| The store records the signed consent and logs each revision. | Section 5, line 102 | "The store records a signed consent record for the signup." |
| The store protects passwords with a modern hash. | Section 5, line 104 | "The store protects passwords with a modern password hash." |
| The store keeps identity proof away from public addoninfo files. | Section 5, line 104 | "The store keeps identity proof away from public addoninfo files." |
| The verified artist account signs each mod record, and the store countersigns the record. | Section 5, line 108 | "The verified artist account signs each mod record with the account key." |
| The first demo lists Ala's public Deadlock mods with the shokado family frontend. | Section 11, lines 249 and 251 | "The first demo is the landing page writer for Ala's public Deadlock mods." |
| The family allows code tools such as Deadlock Model Forge. | Section 6, line 116 | "The family allows code tools such as Deadlock Model Forge." |
| Code tools do not generate models or textures in place of a licensed model or a verified artist. | Section 6, line 116 | "Code tools do not generate models or textures in place of a licensed model or a verified artist." |
| The family bans an asset generated solely by prompting a model provider. | Section 6, line 118 | "The ban covers an asset generated solely by prompting a model provider." |
| An AI writer may check or edit only an asset a person builds. | Section 6, line 120 | "An AI writer may check or edit only the actual asset a person builds." |
| The maker account names the person responsible for each asset. | Section 6, line 122 | "The maker account names the person responsible for each asset." |
| The tools used field names each tool with version. | Section 6, line 122 | "The tools used field names each tool with version." |
| The AI use field states `none` or `check-edit-human-asset`. | Section 6, line 126 | "The allowed AI use values are `none` and `check-edit-human-asset`." |
| A false statement in those fields is a false claim. | Section 6, line 128 | "A false statement in those fields is a false claim." |
| Every mod VPK carries a signed `verified_addoninfo` file. | Section 7, lines 132 and 159 | "Each mod VPK carries its own verified addoninfo file in the VPK root." |
| A VPK without that file is not verified. | Section 7, line 138 | "A VPK without the file is not verified." |

## Record basis and limits

| Item | Value |
| --- | --- |
| Contract | `F:/Documents/civilians/lives/ruan/civilians-legal-contract/contracts/legal_arm_verification_contract.md`, revision 1, 25168 bytes, 393 lines, digest `blake3:a0bebc32fd9f379a4eb62809858e00afbef415e571c90cc2d683f56f1633a466` |
| Contract on merged main | `contracts/legal_arm_verification_contract.md` at `alacripose/civilians` main `8db7529def1959df4ecd8831932fd1c9a4946c1c`, git blob `de2c0539e567c8e6925e6d9a6d950ff64f51fccc`, pull request 13 merged 2026-12-20 |
| Ticket | `F:/Documents/civilians/tickets/T-RUAN-0013.md`, 8760 bytes, 60 lines, digest `blake3:890ee90f819786404e8f94623bc927f1cd0772e5e28ce8205333095d43461a0b` |
| Visual symbol | orange star, baseline from Tartaglini et al., "A Heart Means Recursion" |
| Signup text | 125 words |
| Tools rule | 106 words |

The contract is revision 1 and its ticket records it as awaiting clause 83 adoption.

The record does not name Ala's account as first publisher or call the demo a full signup flow.

The signup clause names the decentralized store and does not name Debian.

Gate result: family gate at revision `1bb99585e0439778d6ff8e05e2d1c9976c0c4545`, sha256 `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7`, returns state `pass` and `0` findings.
