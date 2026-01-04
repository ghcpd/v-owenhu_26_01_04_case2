import os
import subprocess
import platform
import datetime

LOG_FILE = "logs/test_run.log"

def log(message):
    timestamp = datetime.datetime.now().isoformat()
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - {message}\n")
    print(message)

def detect_environment():
    system = platform.system()
    if system == "Windows":
        return "windows"
    elif system in ["Linux", "Darwin"]:
        return "unix"
    else:
        return "unknown"

def run_test(file_name, expected_fail=False):
    log(f"Testing {file_name}...")
    try:
        result = subprocess.run(["python", file_name], capture_output=True, text=True, timeout=30)
        output = result.stdout + result.stderr
        log(f"Command output: {output}")
        if expected_fail:
            if result.returncode != 0:
                log(f"TEST PASSED: {file_name} failed as expected")
                return True
            else:
                log(f"TEST FAILED: {file_name} should have failed but passed")
                return False
        else:
            if result.returncode == 0:
                log(f"TEST PASSED: {file_name} passed")
                return True
            else:
                log(f"TEST FAILED: {file_name} should have passed but failed")
                return False
    except subprocess.TimeoutExpired:
        log(f"TEST FAILED: {file_name} timed out")
        return False

def main():
    os.makedirs("logs", exist_ok=True)
    env = detect_environment()
    log(f"Detected environment: {env}")

    if env == "windows":
        # Run tests directly since on Windows
        success1 = run_test("input_backup.py", expected_fail=True)
        success2 = run_test("input.py", expected_fail=False)
    elif env == "unix":
        # Run the shell script
        try:
            result = subprocess.run(["bash", "run_test.sh"], capture_output=True, text=True)
            log(f"run_test.sh output: {result.stdout}")
            log(f"run_test.sh errors: {result.stderr}")
            success1 = success2 = result.returncode == 0
        except FileNotFoundError:
            log("run_test.sh not found, running tests directly")
            success1 = run_test("input_backup.py", expected_fail=True)
            success2 = run_test("input.py", expected_fail=False)
    else:
        log("Unknown environment, running tests directly")
        success1 = run_test("input_backup.py", expected_fail=True)
        success2 = run_test("input.py", expected_fail=False)

    if success1 and success2:
        log("All tests passed")
    else:
        log("Some tests failed")

if __name__ == "__main__":
    main()