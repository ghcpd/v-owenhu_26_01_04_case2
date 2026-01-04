# Secure hardening for `input.py` (audit + fixes)

Overview
- This workspace contains a security-hardened version of `input.py`, a full backup of the original (`input_backup.py`), a machine-readable hardening report (`report.json`), and automated tests/scripts to validate hardening.

Files generated
- `input_backup.py` — exact, unmodified copy of the original source (kept for comparison and tests).
- `input.py` — hardened, production-ready implementation (safe defaults, input validation, logging).
- `report.json` — structured hardening findings and explanations.
- `requirements.txt` — pinned runtime dependency list.
- `Dockerfile` — container image following basic container-hardening practices.
- `setup.sh` — creates a venv and prepares the environment (Linux/macOS).
- `run_test.sh` / `run_test.bat` — platform-specific test orchestrators.
- `auto_test.py` — automatic test runner (detects environment, runs tests, writes logs).
- `logs/test_run.log` — test execution log (created when tests are run).

Goals
- Demonstrate preventive hardening: no eval(), no hard-coded secrets, safe file permissions, parameterized SQL, strong password hashing, conservative network behavior, and clear observability.

Quickstart (Linux/macOS)
1. Create a Python venv and install dependencies:
   ./setup.sh

2. Configure secrets (example):
   echo "APP_API_KEY=change-me" > .env
   export APP_API_KEY=change-me

3. Run the tests:
   ./run_test.sh

Quickstart (Windows — PowerShell)
1. Create and activate a virtual env and install requirements:
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt

2. Set required env vars (PowerShell):
   $env:APP_API_KEY = 'change-me'

3. Run the tests:
   .\run_test.bat

What the tests do
- Static checks: detect use of `eval()`, hard-coded API keys, disabled TLS verification, MD5 usage, and world-writable temporary files.
- Dynamic checks: verify secure password hashing, restrictive temp-file permissions, resistance to SQL injection, and URL-scheme validation for network calls.
- Expected results: `input_backup.py` SHOULD fail at least one check; `input.py` SHOULD pass all checks.

Using `auto_test.py`
- Automatic environment detection (Windows / Linux / macOS / Docker).
- Usage:
  - Run full suite: `python auto_test.py`
  - Run single target: `python auto_test.py --target input.py`
- Logs are written to `logs/test_run.log` with timestamps and per-target results.

How to interpret results
- TEST PASSED (exit code 0): target met the hardening checks implemented by the test suite.
- TEST FAILED (non-zero): one or more hardening checks did not pass — see `logs/test_run.log` for details.

Notes and limitations
- The automated tests focus on preventive hardening patterns (safe parsing, permissions, SQL parameterization, etc.). They are not an exploit scanner and do not replace a full security assessment.
- The hardened code uses only standard library + `requests`. If `requests` is unavailable, network-related tests are skipped with informative messages.

If you want, I can:
- Add unit tests (pytest) and CI workflow (GitHub Actions) to enforce these checks on each push. ✅
