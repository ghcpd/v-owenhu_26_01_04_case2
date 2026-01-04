#!/usr/bin/env bash
set -euo pipefail

LOGS=logs
mkdir -p "$LOGS"

echo "Running input_backup.py" | tee "$LOGS/backup_run.log"
python input_backup.py 2>&1 | tee -a "$LOGS/backup_run.log" || true

echo "Running input.py" | tee "$LOGS/hardened_run.log"
python input.py 2>&1 | tee -a "$LOGS/hardened_run.log"

# Run the cross-platform function tests
python function_tests.py 2>&1 | tee -a "$LOGS/function_tests.log"

RET=$?
if [ "$RET" -ne 0 ]; then
    echo "function_tests.py reported failures (exit $RET)" >&2
    exit $RET
fi