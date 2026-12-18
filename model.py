#!/usr/bin/env python3
"""Deterministic model of MPTokenIssuanceCreate acceptance logic.

Transcribed from postfiatorg/postfiatd commit
0085a1ff885d6a446369cf73a4430f75af22be55:
  src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp (183 lines)
  include/xrpl/protocol/Protocol.h (bound constants)
  include/xrpl/protocol/TxFlags.h (flag masks)
  include/xrpl/protocol/LedgerFormats.h (lsf/lsmf bit values)

This is a logic model, not a node: it proves the transcribed decision
table behaves as documented. It does not execute a ledger, serialize a
transaction, or verify a signature. See SAFETY-BOUNDARY.md.
"""
import hashlib
import json
import pathlib
import sys

# Bound constants, Protocol.h at the pinned commit:
#   L86  maxTransferFee = 50000
#   L254 maxMPTokenMetadataLength = 1024
#   L257 maxMPTokenAmount = 0x7FFF'FFFF'FFFF'FFFF (2**63 - 1)
MAX_TRANSFER_FEE = 50000
MAX_METADATA_LENGTH = 1024
MAX_MPTOKEN_AMOUNT = 2**63 - 1

# LedgerFormats.h L183-L189, L191-L198
LSF_MPT_LOCKED = 0x00000001
LSF_MPT_CAN_LOCK = 0x00000002
LSF_MPT_REQUIRE_AUTH = 0x00000004
LSF_MPT_CAN_ESCROW = 0x00000008
LSF_MPT_CAN_TRADE = 0x00000010
LSF_MPT_CAN_TRANSFER = 0x00000020
LSF_MPT_CAN_CLAWBACK = 0x00000040
MUTABLE_VALID_BITS = (
    0x00000002 | 0x00000004 | 0x00000008 | 0x00000010
    | 0x00000020 | 0x00000040 | 0x00010000 | 0x00020000
)
# TxFlags.h L167-L169: the mutable mask holds the INVALID bits.
TMF_MUTABLE_INVALID_MASK = (~MUTABLE_VALID_BITS) & 0xFFFFFFFF
# TxFlags.h L154-L155: create flags mask holds invalid bits; tfUniversal
# bits are stripped again when stored (MPTokenIssuanceCreate.cpp L128).
TF_UNIVERSAL = 0x80000000  # tfFullyCanonicalSig, stripped on store

RESULTS = []


def case(name, category, inputs, got, want):
    ok = got == want
    digest = hashlib.sha256(
        json.dumps([name, inputs, got, want], sort_keys=True).encode()
    ).hexdigest()
    RESULTS.append(ok)
    print(
        f"case={name} category={category} input={json.dumps(inputs, sort_keys=True)} "
        f"observed={got} expected={want} status={'PASS' if ok else 'FAIL'} sha256={digest}"
    )


def check_extra_features(domain_present, permissioned_domains, single_asset_vault,
                         mutable_present, dynamic_mpt):
    """MPTokenIssuanceCreate.cpp L28-L41."""
    if domain_present and not (permissioned_domains and single_asset_vault):
        return False
    if mutable_present and not dynamic_mpt:
        return False
    return True


def preflight(mutable_flags=None, transfer_fee=None, flags=0,
              domain_id=None, metadata_len=None, maximum_amount=None):
    """MPTokenIssuanceCreate.cpp L50-L97, branch order preserved."""
    if mutable_flags is not None and (
        mutable_flags == 0 or mutable_flags & TMF_MUTABLE_INVALID_MASK
    ):
        return "temINVALID_FLAG"
    if transfer_fee is not None:
        if transfer_fee > MAX_TRANSFER_FEE:
            return "temBAD_TRANSFER_FEE"
        if transfer_fee > 0 and not (flags & LSF_MPT_CAN_TRANSFER):
            return "temMALFORMED"
    if domain_id is not None:
        if domain_id == 0:
            return "temMALFORMED"
        if not (flags & LSF_MPT_REQUIRE_AUTH):
            return "temMALFORMED"
    if metadata_len is not None and (
        metadata_len == 0 or metadata_len > MAX_METADATA_LENGTH
    ):
        return "temMALFORMED"
    if maximum_amount is not None and (
        maximum_amount == 0 or maximum_amount > MAX_MPTOKEN_AMOUNT
    ):
        return "temMALFORMED"
    return "tesSUCCESS"


def create(account_exists, prior_balance, reserve_required, dir_insert_ok,
           flags=0, sequence=7):
    """MPTokenIssuanceCreate.cpp L99-L160, observable outcomes only."""
    if not account_exists:
        return "tecINTERNAL"
    if prior_balance is not None and prior_balance < reserve_required:
        return "tecINSUFFICIENT_RESERVE"
    if not dir_insert_ok:
        return "tecDIR_FULL"
    stored_flags = flags & ~TF_UNIVERSAL & 0xFFFFFFFF
    return (
        f"tesSUCCESS:stored_flags=0x{stored_flags:08x}"
        f":outstanding=0:sequence={sequence}:owner_count+1"
    )


def main():
    # --- Acceptance: feature gates (L28-L41) ---
    case("plain-create-features-ok", "acceptance",
         {"domain": False, "mutable": False},
         check_extra_features(False, False, False, False, False), True)
    case("domain-features-both-ok", "acceptance",
         {"domain": True, "permissioned_domains": True, "single_asset_vault": True},
         check_extra_features(True, True, True, False, False), True)
    case("mutable-dynamic-ok", "acceptance",
         {"mutable": True, "dynamic_mpt": True},
         check_extra_features(False, False, False, True, True), True)

    # --- Acceptance: boundary values inside the bounds ---
    case("transfer-fee-at-max", "acceptance",
         {"transfer_fee": MAX_TRANSFER_FEE, "flags": LSF_MPT_CAN_TRANSFER},
         preflight(transfer_fee=MAX_TRANSFER_FEE, flags=LSF_MPT_CAN_TRANSFER),
         "tesSUCCESS")
    case("transfer-fee-zero-without-transferable", "acceptance",
         {"transfer_fee": 0, "flags": 0},
         preflight(transfer_fee=0, flags=0), "tesSUCCESS")
    case("metadata-at-max", "acceptance",
         {"metadata_len": MAX_METADATA_LENGTH},
         preflight(metadata_len=MAX_METADATA_LENGTH), "tesSUCCESS")
    case("metadata-minimum", "acceptance", {"metadata_len": 1},
         preflight(metadata_len=1), "tesSUCCESS")
    case("maximum-amount-at-max", "acceptance",
         {"maximum_amount": MAX_MPTOKEN_AMOUNT},
         preflight(maximum_amount=MAX_MPTOKEN_AMOUNT), "tesSUCCESS")
    case("maximum-amount-minimum", "acceptance", {"maximum_amount": 1},
         preflight(maximum_amount=1), "tesSUCCESS")
    case("mutable-flags-all-valid-bits", "acceptance",
         {"mutable_flags": MUTABLE_VALID_BITS},
         preflight(mutable_flags=MUTABLE_VALID_BITS), "tesSUCCESS")
    case("domain-with-require-auth-ok", "acceptance",
         {"domain_id": 1, "flags": LSF_MPT_REQUIRE_AUTH},
         preflight(domain_id=1, flags=LSF_MPT_REQUIRE_AUTH), "tesSUCCESS")
    case("full-valid-combination", "acceptance",
         {"mutable_flags": 0x00020000, "transfer_fee": 10,
          "flags": LSF_MPT_CAN_TRANSFER | LSF_MPT_REQUIRE_AUTH,
          "domain_id": 1, "metadata_len": 10, "maximum_amount": 1000},
         preflight(mutable_flags=0x00020000, transfer_fee=10,
                   flags=LSF_MPT_CAN_TRANSFER | LSF_MPT_REQUIRE_AUTH,
                   domain_id=1, metadata_len=10, maximum_amount=1000),
         "tesSUCCESS")
    case("create-ok", "acceptance",
         {"account_exists": True, "prior_balance": 300, "reserve": 200,
          "dir_insert_ok": True, "flags": LSF_MPT_CAN_TRANSFER},
         create(True, 300, 200, True, flags=LSF_MPT_CAN_TRANSFER),
         "tesSUCCESS:stored_flags=0x00000020:outstanding=0:sequence=7:owner_count+1")
    case("create-at-exact-reserve", "acceptance",
         {"prior_balance": 200, "reserve": 200},
         create(True, 200, 200, True),
         "tesSUCCESS:stored_flags=0x00000000:outstanding=0:sequence=7:owner_count+1")
    case("create-no-prior-balance-skips-reserve-check", "acceptance",
         {"prior_balance": None, "reserve": 200},
         create(True, None, 200, True),
         "tesSUCCESS:stored_flags=0x00000000:outstanding=0:sequence=7:owner_count+1")
    case("universal-flag-stripped-on-store", "acceptance",
         {"flags": TF_UNIVERSAL | LSF_MPT_CAN_LOCK},
         create(True, 300, 200, True, flags=TF_UNIVERSAL | LSF_MPT_CAN_LOCK),
         "tesSUCCESS:stored_flags=0x00000002:outstanding=0:sequence=7:owner_count+1")

    # --- Negative / rejection ---
    case("domain-missing-vault-feature", "negative",
         {"domain": True, "permissioned_domains": True, "single_asset_vault": False},
         check_extra_features(True, True, False, False, False), False)
    case("domain-missing-domains-feature", "negative",
         {"domain": True, "permissioned_domains": False, "single_asset_vault": True},
         check_extra_features(True, False, True, False, False), False)
    case("mutable-without-dynamic-feature", "negative",
         {"mutable": True, "dynamic_mpt": False},
         check_extra_features(False, False, False, True, False), False)
    case("mutable-flags-empty", "negative", {"mutable_flags": 0},
         preflight(mutable_flags=0), "temINVALID_FLAG")
    case("mutable-flags-locked-bit-not-mutable", "negative",
         {"mutable_flags": LSF_MPT_LOCKED},
         preflight(mutable_flags=LSF_MPT_LOCKED), "temINVALID_FLAG")
    case("mutable-flags-unknown-high-bit", "negative",
         {"mutable_flags": 0x80000000},
         preflight(mutable_flags=0x80000000), "temINVALID_FLAG")
    case("transfer-fee-over-max", "negative",
         {"transfer_fee": MAX_TRANSFER_FEE + 1, "flags": LSF_MPT_CAN_TRANSFER},
         preflight(transfer_fee=MAX_TRANSFER_FEE + 1, flags=LSF_MPT_CAN_TRANSFER),
         "temBAD_TRANSFER_FEE")
    case("transfer-fee-without-transferable", "negative",
         {"transfer_fee": 10, "flags": 0},
         preflight(transfer_fee=10, flags=0), "temMALFORMED")
    case("zero-domain-id", "negative",
         {"domain_id": 0, "flags": LSF_MPT_REQUIRE_AUTH},
         preflight(domain_id=0, flags=LSF_MPT_REQUIRE_AUTH), "temMALFORMED")
    case("domain-without-require-auth", "negative",
         {"domain_id": 1, "flags": 0},
         preflight(domain_id=1, flags=0), "temMALFORMED")
    case("metadata-empty", "negative", {"metadata_len": 0},
         preflight(metadata_len=0), "temMALFORMED")
    case("metadata-over-max", "negative",
         {"metadata_len": MAX_METADATA_LENGTH + 1},
         preflight(metadata_len=MAX_METADATA_LENGTH + 1), "temMALFORMED")
    case("maximum-amount-zero", "negative", {"maximum_amount": 0},
         preflight(maximum_amount=0), "temMALFORMED")
    case("maximum-amount-over-63bit", "negative",
         {"maximum_amount": MAX_MPTOKEN_AMOUNT + 1},
         preflight(maximum_amount=MAX_MPTOKEN_AMOUNT + 1), "temMALFORMED")
    case("create-missing-account", "negative", {"account_exists": False},
         create(False, None, 0, True), "tecINTERNAL")
    case("create-insufficient-reserve", "negative",
         {"prior_balance": 199, "reserve": 200},
         create(True, 199, 200, True), "tecINSUFFICIENT_RESERVE")
    case("create-owner-dir-full", "negative", {"dir_insert_ok": False},
         create(True, 300, 200, False), "tecDIR_FULL")

    # --- Branch-order: first failing check wins (preflight order) ---
    case("order-mutable-before-fee", "negative",
         {"mutable_flags": 0, "transfer_fee": MAX_TRANSFER_FEE + 1},
         preflight(mutable_flags=0, transfer_fee=MAX_TRANSFER_FEE + 1,
                   flags=LSF_MPT_CAN_TRANSFER),
         "temINVALID_FLAG")
    case("order-fee-bound-before-transferable", "negative",
         {"transfer_fee": MAX_TRANSFER_FEE + 1, "flags": 0},
         preflight(transfer_fee=MAX_TRANSFER_FEE + 1, flags=0),
         "temBAD_TRANSFER_FEE")

    # --- Integrity: manifest of this pack ---
    root = pathlib.Path(__file__).resolve().parents[1]
    recorded = {}
    manifest = root / "evidence" / "SHA256SUMS"
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            digest, _, path = line.partition("  ")
            recorded[path.strip()] = digest
    for name in ["README.md", "EVIDENCE-INDEX.md", "SAFETY-BOUNDARY.md"]:
        actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
        case(f"manifest-{name}", "integrity",
             {"file": name, "sha256": actual}, actual, recorded.get(name, ""))
    tampered = hashlib.sha256((root / "README.md").read_bytes() + b"tamper").hexdigest()
    case("manifest-tamper-detected", "integrity",
         {"file": "README.md", "tampered_sha256": tampered},
         tampered != recorded.get("README.md"), True)
    print(f"manifest-tamper recorded={recorded.get('README.md')} actual={tampered}")

    print(f"cases={len(RESULTS)} passed={sum(RESULTS)}")
    print("harness=PASS" if all(RESULTS) else "harness=FAIL")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
