# Evidence Index

Pinned upstream: `postfiatorg/postfiatd` commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. Unless stated otherwise,
line citations are to
`src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp` (183 lines at that
commit), verified in a local sparse checkout of the pinned commit on
2026-12-18. Bound constants are in `include/xrpl/protocol/Protocol.h`;
flag masks in `include/xrpl/protocol/TxFlags.h`; ledger flag bits in
`include/xrpl/protocol/LedgerFormats.h`.

Every executed case below appears in `evidence/harness.log` with its
full input, observed result, expected result, and a full SHA-256
digest of the case record. Command for all cases: `bash run_all.sh`
(exit 0, `harness=PASS`).

## A. Acceptance claims

| ID | Claim | Source | Cases (input → expected) |
|---|---|---|---|
| A1 | Plain issuance (no domain, no mutable flags) passes feature gating | L28-L41 | `plain-create-features-ok` → features ok |
| A2 | Domain issuance passes when both PermissionedDomains and SingleAssetVault are enabled | L31-L34 | `domain-features-both-ok` → ok |
| A3 | Mutable flags pass when DynamicMPT is enabled | L36-L38 | `mutable-dynamic-ok` → ok |
| A4 | Transfer fee at the maximum (50000, Protocol.h L86) is accepted with can-transfer set | L59-L67 | `transfer-fee-at-max` fee=50000 → `tesSUCCESS` |
| A5 | Zero transfer fee is accepted without can-transfer | L64-L67 | `transfer-fee-zero-without-transferable` → `tesSUCCESS` |
| A6 | Metadata length 1 and 1024 (Protocol.h L254) are accepted | L80-L85 | `metadata-minimum`, `metadata-at-max` → `tesSUCCESS` |
| A7 | Maximum amount 1 and 2^63-1 (Protocol.h L257) are accepted | L88-L95 | `maximum-amount-minimum`, `maximum-amount-at-max` → `tesSUCCESS` |
| A8 | All eight valid mutable-flag bits together are accepted (LedgerFormats.h L191-L198) | L55-L57, TxFlags.h L167-L169 | `mutable-flags-all-valid-bits` → `tesSUCCESS` |
| A9 | Non-zero domain with require-auth is accepted | L70-L78 | `domain-with-require-auth-ok` → `tesSUCCESS` |
| A10 | Full valid field combination passes preflight | L50-L97 | `full-valid-combination` → `tesSUCCESS` |
| A11 | Create succeeds: stored flags, outstanding amount 0, sequence recorded, owner count +1 | L127-L158 | `create-ok` → `tesSUCCESS:...outstanding=0...owner_count+1` |
| A12 | Prior balance exactly equal to the reserve requirement passes | L109-L112 | `create-at-exact-reserve` → `tesSUCCESS` |
| A13 | Absent prior balance skips the reserve check in `create` | L109-L112 | `create-no-prior-balance-skips-reserve-check` → `tesSUCCESS` |
| A14 | Universal flag bits are stripped from stored issuance flags | L128 | `universal-flag-stripped-on-store` → stored `0x00000002` |

## N. Negative / rejection claims

| ID | Claim | Source | Cases (input → expected) |
|---|---|---|---|
| N1 | Domain without SingleAssetVault fails feature gating | L31-L34 | `domain-missing-vault-feature` → rejected |
| N2 | Domain without PermissionedDomains fails feature gating | L31-L34 | `domain-missing-domains-feature` → rejected |
| N3 | Mutable flags without DynamicMPT fail feature gating | L36-L38 | `mutable-without-dynamic-feature` → rejected |
| N4 | Empty mutable flags are invalid | L55-L57 | `mutable-flags-empty` → `temINVALID_FLAG` |
| N5 | The locked bit (0x1) is not a mutable-flag bit | L55-L57, LedgerFormats.h L183, L191-L198 | `mutable-flags-locked-bit-not-mutable` → `temINVALID_FLAG` |
| N6 | Unknown high mutable-flag bit is invalid | L55-L57 | `mutable-flags-unknown-high-bit` → `temINVALID_FLAG` |
| N7 | Transfer fee 50001 exceeds the maximum | L61-L62 | `transfer-fee-over-max` → `temBAD_TRANSFER_FEE` |
| N8 | Non-zero fee without can-transfer is malformed | L64-L67 | `transfer-fee-without-transferable` → `temMALFORMED` |
| N9 | Zero domain id is malformed | L72-L73 | `zero-domain-id` → `temMALFORMED` |
| N10 | Domain without require-auth is malformed | L75-L77 | `domain-without-require-auth` → `temMALFORMED` |
| N11 | Empty metadata is malformed | L82-L84 | `metadata-empty` → `temMALFORMED` |
| N12 | Metadata length 1025 is malformed | L82-L84 | `metadata-over-max` → `temMALFORMED` |
| N13 | Maximum amount zero is malformed | L90-L91 | `maximum-amount-zero` → `temMALFORMED` |
| N14 | Maximum amount 2^63 is malformed (63-bit bound) | L93-L94 | `maximum-amount-over-63bit` → `temMALFORMED` |
| N15 | Missing issuer account errors internally | L105-L107 | `create-missing-account` → `tecINTERNAL` |
| N16 | Prior balance one unit below reserve is rejected | L109-L112 | `create-insufficient-reserve` → `tecINSUFFICIENT_RESERVE` |
| N17 | Owner-directory insert failure is rejected | L119-L125 | `create-owner-dir-full` → `tecDIR_FULL` |
| N18 | Preflight branch order: mutable-flag failure wins over fee failure | L55-L62 | `order-mutable-before-fee` → `temINVALID_FLAG` |
| N19 | Fee bound is checked before fee/transferable coupling | L61-L67 | `order-fee-bound-before-transferable` → `temBAD_TRANSFER_FEE` |

## S. Safety / invariant claims (scoped)

Each claim is proven only for the transcribed logic at the pinned
commit, under the executed inputs. Wording is deliberately narrow.

| ID | Invariant | Basis | Cases |
|---|---|---|---|
| S1 | A domain-bound issuance is necessarily require-auth; a public domain issuance cannot be constructed through this path | L75-L77 | N9, N10, A9 |
| S2 | A transfer fee cannot exist on a non-transferable issuance | L64-L67 | N8, A4, A5 |
| S3 | Mutable-flag and domain capabilities are separately amendment-gated; neither leaks in without its feature | L31-L38 | N1-N3, A2, A3 |
| S4 | Field bounds are hard: fee ≤ 50000, metadata ≤ 1024 bytes, maximum amount ≤ 2^63-1, with the boundary itself accepted and boundary+1 rejected | L61-L94, Protocol.h L86, L254, L257 | A4, A6, A7, N7, N12, N14 |
| S5 | Outstanding amount starts at 0; issuance creation itself mints nothing | L130 | A11 |
| S6 | Reserve is enforced against prior balance for owner count + 1 when a prior balance is supplied | L109-L112 | A12, N16 |
| S7 | Stored flags exclude universal bits; only issuance flags persist | L128 | A14 |
| S8 | The issuer recorded on the issuance is the transaction account; there is no separate issuer field to spoof in this transaction shape | L129, L164-L179 (`account_` passed as `args.account`) | source inspection; A11 |

## I. Integrity claims

| ID | Claim | Cases |
|---|---|---|
| I1 | Key evidence files match the committed SHA-256 manifest | `manifest-README.md`, `manifest-EVIDENCE-INDEX.md`, `manifest-SAFETY-BOUNDARY.md` |
| I2 | A one-word tamper of a manifested file changes its digest and is detected | `manifest-tamper-detected` (full recorded/actual digests in log) |

## U. Unproven / out of scope

See `SAFETY-BOUNDARY.md`. In short: no live ledger execution, no
serialization or signature verification, no replay/resubmission test,
no duplicate-issuance ledger test, no failure-atomicity proof, no
asset-scale validation claim (no scale check exists in this file),
no economic/custody/front-end/key-management claim, and no statement
about any commit other than the pinned one or any network
configuration.
