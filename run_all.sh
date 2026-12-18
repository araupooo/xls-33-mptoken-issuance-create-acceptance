#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Verify the committed manifest BEFORE regeneration, so a tampered
# evidence file aborts the run instead of being silently re-hashed.
if [ -f evidence/SHA256SUMS ]; then
  sha256sum -c evidence/SHA256SUMS
fi
python3 harness/model.py | tee evidence/harness.log
grep -q '^harness=PASS$' evidence/harness.log
sha256sum README.md EVIDENCE-INDEX.md SAFETY-BOUNDARY.md ENVIRONMENT.md \
  PROVENANCE.md harness/model.py evidence/harness.log > evidence/SHA256SUMS
sha256sum -c evidence/SHA256SUMS
