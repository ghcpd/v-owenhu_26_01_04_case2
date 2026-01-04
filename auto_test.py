import os
import platform
import subprocess
import sys
import time
from datetime import datetime

LOG_DIR = os.path.join("logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")

os.makedirs(LOG_DIR, exist_ok=True)


def detect_environment() -> str:
    system = platform.system().lower()
    is_docker = False
    if os.path.exists('/.dockerenv'):
        is_docker = True
    elif os.path.exists('/proc/1/cgroup'):
        try:
            with open('/proc/1/cgroup', 'r') as f:
                content = f.read()
                if 'docker' in content or 'kubepods' in content:
                    is_docker = True
        except Exception:
            is_docker = False
    return 'docker' if is_docker else system


def log_entry(tested: str, output: str, status: str) -> None:
    ts = datetime.utcnow().isoformat() + "Z"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{ts} | {tested} | {status}\n")
        f.write(output + "\n---\n")


def run_backup_checks() -> bool:
    """Run static checks against input_backup.py; return True if check detects insecure patterns (i.e., expected failure)."""
    import re
    s = open("input_backup.py", "r", encoding="utf-8").read()
    checks = [
        (r"md5", "uses MD5 hashing"),
        (r"eval\(|\beval\b", "uses eval()"),
        (r"verify=False", "disables TLS verification"),
        (r"API_KEY\s*=", "hardcoded API key"),
        (r"/tmp/app.db", "hardcoded DB_PATH"),
        (r"S_IRWXG|S_IRWXO|stat\.S_IRWXG", "world/group writable file perms"),
    ]
    found = []
    for pat, msg in checks:
        if re.search(pat, s):
            found.append((pat, msg))
    out = "\n".join([f"FOUND: {m} (pattern: {p})" for p, m in found]) or "no insecure patterns found"
    status = "TEST FAILED" if found else "TEST PASSED"
    log_entry("input_backup.py", out, status)
    return bool(found)


def run_hardened_selftest() -> bool:
    # Run input.py --self-test
    p = subprocess.run([sys.executable, "input.py", "--self-test"], capture_output=True, text=True)
    out = p.stdout + "\n" + p.stderr
    status = "TEST PASSED" if p.returncode == 0 else "TEST FAILED"
    log_entry("input.py", out, status)
    return p.returncode == 0


if __name__ == "__main__":
    env = detect_environment()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n==== TEST RUN: {datetime.utcnow().isoformat()} (env={env}) ====\n")

    backup_has_issues = run_backup_checks()
    hardened_ok = run_hardened_selftest()

    # Expected: backup_has_issues == True (backup fails checks), hardened_ok == True
    overall_ok = backup_has_issues and hardened_ok

    summary = (
        "OVERALL: PASS" if overall_ok else "OVERALL: FAIL"
    )
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(summary + "\n")

    if overall_ok:
        print(summary)
        sys.exit(0)
    else:
        print(summary)
        sys.exit(3)