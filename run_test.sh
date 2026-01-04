#!/bin/bash

# Test script for Linux/macOS

set -e

echo "Running tests..."

# Test input_backup.py - expected to fail
echo "Testing input_backup.py..."
if python input_backup.py; then
    echo "ERROR: input_backup.py should have failed"
    exit 1
else
    echo "input_backup.py failed as expected"
fi

# Test input.py - expected to pass
echo "Testing input.py..."
if python input.py; then
    echo "input.py passed"
else
    echo "ERROR: input.py should have passed"
    exit 1
fi

echo "All tests completed successfully"