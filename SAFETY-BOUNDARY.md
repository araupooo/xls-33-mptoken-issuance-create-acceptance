# Safety Boundary — What This Pack Does Not Prove

This pack is acceptance evidence for a transcribed decision table. It
is not a safety proof of the MPTokenIssuanceCreate feature, and it
must not be read as one. Precisely, the following are **not proven**
here:

## Execution scope

- **No live ledger execution.** No transaction was serialized, signed,
  submitted, or validated on any PostFiat/XRPL network, testnet,
  devnet, or local node. No ledger objects, transaction hashes, or
  node error responses exist in this pack because none were produced.
  The harness (`harness/model.py`) is a deterministic Python
  transcription of the pinned source logic.
- **Transcription risk.** The model was transcribed by hand from the
  pinned source. A transcription error that mirrors a documentation
  error would pass. Mitigation in-pack: every branch cites its source
  lines, and `README.md` gives the sparse-checkout commands to diff
  the model against the pinned commit directly.
- **Single pinned commit.** All citations are to postfiatd commit
  `0085a1ff885d6a446369cf73a4430f75af22be55`. Other commits, branches,
  amendment states, and network configurations were not examined.

## Untested safety properties

- **Replay / resubmission resistance** — not tested. Sequence handling
  lives outside `MPTokenIssuanceCreate.cpp`; only the sequence being
  recorded on the issuance (L132) and used in the issuance id (L114)
  is source-visible here.
- **Duplicate / conflicting issuance on-ledger** — not tested. The
  owner-directory insert failure path (`tecDIR_FULL`, L119-L125) is
  modelled, but no second issuance with a colliding id was created
  on a ledger.
- **Failure atomicity** — not proven. `create` inserts the issuance
  (L152) and then adjusts owner count (L156); whether a failure
  between those steps rolls back depends on view/apply machinery
  outside this file.
- **Authorization beyond account shape** — the issuer is the
  transaction account (S8), but signature verification, regular-key
  and signer-list authorization, and account-deletion interaction
  were not executed. The missing-account path (`tecINTERNAL`,
  L105-L107) is modelled only.
- **Asset scale validation** — this file performs no asset-scale
  range check (the value is stored as given, L137-L138). Whether
  another layer bounds it was not examined; no claim is made either
  way.
- **Malformed-input handling at the wire layer** — missing required
  fields, wrong field types, and serialization errors are handled
  outside this file and were not tested. Only the field-value checks
  inside `preflight` are covered.
- **Transfer, clawback, lock, escrow, trade behaviour after
  issuance** — out of scope. This pack covers creation only; the
  flags' downstream enforcement is not evidenced here.
- **Resource exhaustion / load** — not tested. Reserve enforcement
  (S6) is modelled per-transaction; no load test was run.
- **Invariant-check layer** — post-apply invariant checks elsewhere
  in the codebase were not audited for this pack.

## Explicitly not claimed

- Production readiness.
- Mainnet compatibility or mainnet behaviour.
- Economic safety (pricing, liquidity, fee-market effects).
- Custody safety or key-management safety.
- Front-end / wallet safety.
- Safety of any amendment or network configuration not named above.
- That the words "safe" or "secure" apply to the feature as a whole.
  Where this pack uses invariant language, it is tied to the specific
  source line and executed case in `EVIDENCE-INDEX.md` section S.
