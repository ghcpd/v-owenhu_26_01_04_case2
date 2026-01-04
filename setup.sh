#!/bin/bash
set -e

# setup.sh - Secure environment setup for Linux/macOS

echo "=== Hardened Application Setup ==="

# Create virtual environment with secure permissions
python3 -m venv venv
chmod 700 venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip and setuptools to latest secure versions
pip install --upgrade pip setuptools wheel

# Install dependencies with pinned versions
pip install -r requirements.txt

# Create secure log directory
mkdir -p logs
chmod 700 logs

# Create secure database directory
mkdir -p data
chmod 700 data

# Set secure permissions on configuration files
chmod 600 *.py
chmod 600 requirements.txt

# Create .env file template with secure permissions (mode 600)
if [ ! -f .env ]; then
    cat > .env.template << 'EOF'
# Set API_KEY from environment (required for production)
API_KEY="your_api_key_here"

# Database path (defaults to ./app.db)
DB_PATH="./data/app.db"
EOF
    chmod 600 .env.template
    echo "Created .env.template - copy to .env and set API_KEY"
fi

# Verify Python security settings
python -c "import sys; print(f'Python {sys.version}')"
python -c "from argon2 import PasswordHasher; print('Argon2 module loaded successfully')"

echo "=== Setup Complete ==="
echo "To activate virtual environment: source venv/bin/activate"
echo "To run application: export API_KEY='your_key' && python input.py"
echo "To run tests: bash run_test.sh"
