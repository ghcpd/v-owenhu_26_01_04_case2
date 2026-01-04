#!/usr/bin/env bash
set -euo pipefail

echo "Creating virtual environment and installing dependencies..."
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete. To activate the environment: 'source .venv/bin/activate'"