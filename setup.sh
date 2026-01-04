#!/usr/bin/env bash
set -euo pipefail

# Secure setup script
echo "Setting strict umask and creating virtual environment..."
umask 077
python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install --no-cache-dir -r requirements.txt

echo "Setup complete. To run tests: ./run_test.sh"