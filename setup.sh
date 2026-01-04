#!/bin/bash

# Secure setup script

# Exit on error
set -e

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set secure permissions
chmod 600 input.py
chmod 600 input_backup.py

# Create logs directory
mkdir -p logs
chmod 700 logs

echo "Setup complete. Activate venv with: source venv/bin/activate"