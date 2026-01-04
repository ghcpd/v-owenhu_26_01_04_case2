#!/usr/bin/env bash
set -euo pipefail

# Secure setup script (Linux/macOS)
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# create application data directory with restrictive perms
python - <<'PY'
import os
p = os.path.join(os.path.dirname(__file__), 'data')
if not os.path.exists(p):
    os.makedirs(p, mode=0o700)
print('created data dir:', p)
PY

echo "Done. Create a file '.env' with APP_API_KEY and optional APP_DB_PATH."
