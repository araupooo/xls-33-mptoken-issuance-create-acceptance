# MPTokenIssuanceCreate Acceptance and Safety Evidence Pack

Reviewer-ready evidence pack for the `MPTokenIssuanceCreate` transaction
(XLS-33 multi-purpose tokens) as implemented in
`postfiatorg/postfiatd` at pinned commit
`0085a1ff885d6a446369cf73a4430f75af22be55`.

The pack separates three things that are often conflated:

- **Acceptance evidence** — the transaction logic accepts, rejects, or
  errors exactly as the pinned source prescribes, under stated inputs.
- **Safety/invariant evidence** — properties such as authorization
  shape, issuer control, transfer restriction coupling, and bounded
  fields, each tied to a specific source line and an executed case.
- **Unproven scope** — everything this pack does not establish,
  labelled explicitly in `SAFETY-BOUNDARY.md`. Nothing here implies
  production readiness, mainnet compatibility, or safety beyond the
  executed scope.

## Contents

| File | Purpose |
|---|---|
| `EVIDENCE-INDEX.md` | Every claim mapped to source line, case, command, log, expected result |
| `ENVIRONMENT.md` | Exact execution environment and pinned references |
| `SAFETY-BOUNDARY.md` | What is not proven, item by item |
| `PROVENANCE.md` | Inventory of the prior artifact set and what changed |
| `harness/model.py` | Deterministic transcription of the pinned decision logic |
| `evidence/harness.log` | Unedited harness output (full SHA-256 per case) |
| `evidence/SHA256SUMS` | SHA-256 manifest of key evidence files |
| `evidence/transcript.txt` | Clean-run transcript with exit status |
| `run_all.sh` | One-command reproduction from a clean checkout |

## Reproduce (offline, no node, no funded account)

```bash
git clone https://github.com/araupooo/xls-33-mptoken-issuance-create-acceptance.git
cd xls-33-mptoken-issuance-create-acceptance
bash run_all.sh
```

Expected: exit status `0`, final lines `cases=39 passed=39` and
`harness=PASS`, then `evidence/SHA256SUMS: OK` lines from the manifest
check. Requirements: Python 3 (standard library only) and `sha256sum`.
No network access, testnet endpoint, funded account, or local node is
needed; the harness is a deterministic logic model, not a ledger
execution (see `SAFETY-BOUNDARY.md` for what that does and does not
prove).

To re-check the source citations against the pinned upstream commit:

```bash
git clone --filter=blob:none --sparse https://github.com/postfiatorg/postfiatd.git
cd postfiatd
git sparse-checkout set src/xrpld/app/tx/detail include/xrpl/protocol
git checkout 0085a1ff885d6a446369cf73a4430f75af22be55
sed -n '28,97p' src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp
```
