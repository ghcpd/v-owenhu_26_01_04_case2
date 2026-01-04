#!/usr/bin/env python3
import platform
import subprocess
import shlex
import time
import os
from datetime import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG = os.path.join(LOG_DIR, "test_run.log")

def log(msg):
    ts = datetime.utcnow().isoformat() + "Z"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{ts} {msg}\n")

def run_cmd(cmd, shell=False):
    log(f"RUN: {cmd}")
    try:
        if shell:
            proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
        else:
            proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True, check=True)
        log(f"OUT: {proc.stdout}")
        log(f"ERR: {proc.stderr}")
        return proc.returncode, proc.stdout, proc.stderr
    except subprocess.CalledProcessError as e:
        log(f"EXIT {e.returncode}")
        log(f"OUT: {e.stdout}")
        log(f"ERR: {e.stderr}")
        return e.returncode, e.stdout, e.stderr

def main():
    system = platform.system()
    if system == "Windows":
        cmd = "run_test.bat"
        rc, out, err = run_cmd(cmd, shell=True)
    else:
        # Ensure executable
        os.chmod("run_test.sh", 0o755)
        rc, out, err = run_cmd("./run_test.sh", shell=True)

    overall = "TEST PASSED" if rc == 0 else "TEST FAILED"
    log(f"FINAL_STATUS: {overall} (exit {rc})")
    print(overall)
    return rc

if __name__ == "__main__":
    exit(main())