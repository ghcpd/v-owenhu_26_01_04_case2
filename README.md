# Hardening changes and test harness

Overview
- `input_backup.py` — Exact original source (backup). Intended to demonstrate insecure patterns.
- `input.py` — Hardened, production-ready implementation with input validation, safe crypto, safe config parsing, secure temp/db handling, and a `--self-test` mode.
- `report.json` — Structured hardening report with issue descriptions and line mappings.
- `requirements.txt` — Pinned runtime dependencies.
- `Dockerfile` — Minimal, non-root container image following hardening best practices.
- `setup.sh` — Environment setup script (Linux/macOS) using secure defaults.
- `run_test.sh` / `run_test.bat` — Test scripts that run `input_backup.py` (expected to FAIL) and `input.py` (expected to PASS).
- `auto_test.py` — Automatic test runner that detects the environment and executes tests, writing results to `logs/test_run.log`.
- `logs/test_run.log` — Test run logs (created after running `auto_test.py`).

Quick start
1. Install dependencies (Linux/macOS):
   - bash: `./setup.sh`
2. Run tests manually:
   - Linux/macOS: `./run_test.sh`
   - Windows: `run_test.bat`
3. Run automatic test runner:
   - `python auto_test.py`

Interpreting results
- `input_backup.py` should FAIL the static checks (contains insecure patterns such as MD5, eval, disabled TLS verification).
- `input.py` exposes `--self-test` which returns exit code `0` when all hardening checks pass.
- `logs/test_run.log` contains time-stamped entries for each tested file and the final status (`TEST PASSED` / `TEST FAILED`).

Notes
- `input.py` reads `API_KEY` and `APP_DB_PATH` from environment variables in production; do not store secrets in source control.
- The Dockerfile runs the self-test by default. To run the container:
  - `docker build -t hardened-app . && docker run --rm hardened-app`

Contact
- This workspace was processed by an automated hardening routine. Review `report.json` for details of each change.