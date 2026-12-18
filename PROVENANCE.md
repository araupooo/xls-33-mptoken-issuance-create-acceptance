# Provenance and Changelog

## Inventory of the prior artifact set

Prior public artifact set:
`https://github.com/araupooo/postfiatd-mptokenissuancecreate-assessment`
at commit `eba4a432869eaf33add82147f32a0f9a6c7a4b32`, containing
`README.md`, `report.md`, `harness/mptokenissuancecreate.py`,
`evidence/harness.log`, `evidence/transcript.txt`,
`evidence/SHA256SUMS`, `run_all.sh`, and a CI workflow. It assessed
the same pinned upstream commit
(`0085a1ff885d6a446369cf73a4430f75af22be55`) with 28 modelled cases.

## What this pack adds or reorganizes (2026-12-18)

- A top-level evidence index (`EVIDENCE-INDEX.md`) separating
  acceptance, negative/rejection, scoped safety/invariant, integrity,
  and unproven claims, each mapped to source lines and executed cases.
- An explicit safety-boundary document (`SAFETY-BOUNDARY.md`) naming
  what is not proven: live execution, replay, duplicate issuance,
  failure atomicity, wire-layer malformed input, asset-scale
  validation, downstream flag enforcement, load, production/mainnet
  readiness.
- An environment record (`ENVIRONMENT.md`) with pinned references,
  runtime, and the offline verification path.
- A corrected, expanded harness (`harness/model.py`, 39 cases):
  - Bound values are now cited to their exact definitions
    (`maxTransferFee = 50000`, Protocol.h L86;
    `maxMPTokenMetadataLength = 1024`, L254;
    `maxMPTokenAmount = 2^63 - 1`, L257) instead of being labelled
    modelled, and boundary-accepted cases (fee = 50000, metadata =
    1024, amount = 2^63 - 1) were added alongside boundary+1
    rejections.
  - Mutable-flag validation now uses the real valid-bit set
    (LedgerFormats.h L191-L198) and the inverted invalid-bits mask
    (TxFlags.h L167-L169); the prior harness approximated the mask
    as `0xFF`. The locked bit (0x1) is now an explicit rejection
    case.
  - Added branch-order cases, exact-reserve and absent-prior-balance
    cases, and universal-flag stripping on store (L128).
  - Every case log line carries its full input JSON and a full
    64-hex-char SHA-256 digest; the tamper case prints full recorded
    and actual digests.
- Integrity metadata: `evidence/SHA256SUMS` over the key evidence
  files, generation date in `ENVIRONMENT.md`, and this changelog.

## Working-tree status at generation

Pack generated from a clean directory; upstream citations verified in
a sparse checkout of the pinned commit with a clean working tree at
that commit. No secrets, keys, credentials, account identifiers, or
personal data are included.
