# Execution Environment

Recorded 2026-12-18 (UTC) at pack generation.

## Pinned references

| Item | Value |
|---|---|
| Upstream repository | `https://github.com/postfiatorg/postfiatd` |
| Pinned commit | `0085a1ff885d6a446369cf73a4430f75af22be55` |
| Primary source file | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp` (183 lines at pinned commit) |
| Bound constants | `include/xrpl/protocol/Protocol.h` L86, L254, L257 |
| Flag masks | `include/xrpl/protocol/TxFlags.h` L145-L169 |
| Ledger flag bits | `include/xrpl/protocol/LedgerFormats.h` L183-L198 |
| Prior artifact set | `https://github.com/araupooo/postfiatd-mptokenissuancecreate-assessment` at commit `eba4a432869eaf33add82147f32a0f9a6c7a4b32` |
| This pack | `https://github.com/araupooo/xls-33-mptoken-issuance-create-acceptance` |

## Runtime

| Item | Value |
|---|---|
| OS | Linux x86_64 |
| Python | 3.12.3 (standard library only; no third-party dependencies, no lockfile needed) |
| Shell tools | bash, `sha256sum` (coreutils) |
| Network | Not required. No testnet/devnet endpoint, funded account, or local node is used |
| Amendment/feature flags | Modelled as boolean inputs to `check_extra_features`: PermissionedDomains, SingleAssetVault, DynamicMPT |
| Account roles | Single issuer account (the transaction account); no other roles are exercised |
| Secrets | None. No private keys, seeds, passwords, addresses, or transaction hashes appear in this pack |

## Verification commands

```bash
bash run_all.sh        # manifest check, harness, manifest re-check; exit 0
sha256sum -c evidence/SHA256SUMS
python3 harness/model.py   # case table only; final line harness=PASS
```

Expected key output lines: `cases=39 passed=39`, `harness=PASS`, and
`: OK` for every file in `evidence/SHA256SUMS`. Generated evidence is
written to `evidence/harness.log` and `evidence/SHA256SUMS` by
`run_all.sh`; both are committed so a reviewer can compare without
running anything (offline static verification path).

CI (`.github/workflows/ci.yml`) runs the same commands on
`ubuntu-latest`, plus a tamper-abort job that corrupts a manifested
file and requires the manifest check to fail before regeneration.
