#!/usr/bin/env bash
# Run hardening-aware tests (POSIX)
set -euo pipefail

# Run tests for the original (expected: FAIL) and hardened (expected: PASS)
python auto_test.py --target input_backup.py
RC_BACKUP=$?
python auto_test.py --target input.py
RC_HARDENED=$?

echo "backup rc=$RC_BACKUP hardened rc=$RC_HARDENED"

# Expectation: backup MUST fail at least one check (non-zero), hardened MUST pass (zero)
if [ "$RC_BACKUP" -ne 0 ] && [ "$RC_HARDENED" -eq 0 ]; then
  echo "TEST SUITE: OK (backup failed as expected; hardened passed)"
  exit 0
else
  echo "TEST SUITE: FAILED (unexpected results)"
  exit 2
fi
