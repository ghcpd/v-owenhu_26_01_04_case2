# Security Hardening Project

This project demonstrates security hardening of a Python application. The original vulnerable code in `input.py` has been audited and hardened according to preventive security best practices.

## Generated Files

- `input_backup.py`: Exact copy of the original vulnerable `input.py` before any modifications.
- `input.py`: Hardened version of the application with security improvements.
- `report.json`: Detailed report of all hardening issues identified and resolved.
- `requirements.txt`: Pinned Python dependencies for reproducible builds.
- `Dockerfile`: Containerized deployment with security best practices (non-root user, minimal image).
- `setup.sh`: Secure setup script for Linux/macOS environments.
- `run_test.sh`: Test execution script for Linux/macOS.
- `run_test.bat`: Test execution script for Windows.
- `auto_test.py`: Automated test runner that detects the environment and executes appropriate tests.
- `logs/test_run.log`: Log file containing test execution results with timestamps.

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip

### Linux/macOS
1. Run the setup script: `bash setup.sh`
2. Activate the virtual environment: `source venv/bin/activate`

### Windows
1. Install dependencies: `pip install -r requirements.txt`
2. Ensure Python is in PATH.

### Docker
1. Build the image: `docker build -t hardened-app .`
2. Run the container: `docker run hardened-app`

## Running Tests

### Manual Test Execution

#### Linux/macOS
Run: `bash run_test.sh`

#### Windows
Run: `run_test.bat`

### Automated Test Execution
Run: `python auto_test.py`

The auto_test.py script:
- Detects the runtime environment (Windows/Linux/Docker)
- Runs tests for both `input_backup.py` and `input.py`
- Logs results to `logs/test_run.log`
- `input_backup.py` is expected to fail (demonstrating vulnerabilities)
- `input.py` is expected to pass (demonstrating hardening success)

## Checking Logs
View the test log: `cat logs/test_run.log` (Linux/macOS) or `type logs\test_run.log` (Windows)

Log entries include:
- Timestamp
- Tested file name
- Command output
- Final status: TEST PASSED or TEST FAILED

## Security Improvements Summary
- SQL injection prevention via parameterized queries
- Secure secrets management using environment variables
- Strong password hashing with SHA256 and salt
- SSL/TLS verification enabled for HTTPS requests
- Safe configuration parsing using JSON instead of eval
- Principle of least privilege for file permissions
- Input validation and error handling
- Logging for security monitoring
- Timeouts to prevent resource exhaustion