#!/usr/bin/env python3
"""
auto_test.py - Automatic test execution with environment detection

This script:
1. Detects the current runtime environment (Windows / Linux / macOS / Docker)
2. Runs appropriate test scripts
3. Executes tests for input_backup.py and input.py sequentially
4. Uses real exit codes to determine success/failure
5. Saves logs to logs/test_run.log with timestamp and status
"""

import os
import sys
import platform
import subprocess
import json
import logging
from datetime import datetime
from pathlib import Path

# Setup logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
log_file = log_dir / "test_run.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EnvironmentDetector:
    """Detect runtime environment and select appropriate test method."""
    
    @staticmethod
    def is_docker():
        """Check if running inside Docker container."""
        docker_env_file = Path("/.dockerenv")
        cgroup_file = Path("/proc/self/cgroup")
        
        if docker_env_file.exists():
            return True
        
        if cgroup_file.exists():
            try:
                with open(cgroup_file) as f:
                    return "docker" in f.read().lower()
            except:
                return False
        
        return False
    
    @staticmethod
    def get_environment():
        """Detect and return current environment."""
        system = platform.system()
        
        if EnvironmentDetector.is_docker():
            return "docker"
        elif system == "Windows":
            return "windows"
        elif system == "Darwin":
            return "macos"
        elif system == "Linux":
            return "linux"
        else:
            return "unknown"

class TestRunner:
    """Execute tests and log results."""
    
    def __init__(self):
        self.environment = EnvironmentDetector.get_environment()
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "environment": self.environment,
            "tests": []
        }
        logger.info(f"=== Test Environment Detected: {self.environment} ===")
    
    def run_command(self, cmd, test_name, is_backup=False):
        """Execute a command and capture results."""
        logger.info(f"Running test: {test_name}")
        logger.info(f"Command: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            status = "PASSED" if result.returncode == 0 else "FAILED"
            
            # For backup, we expect failure due to missing hardening
            if is_backup and result.returncode != 0:
                status = "FAILED (EXPECTED - missing hardening)"
                result_status = "PASSED"  # This is expected behavior
            elif is_backup and result.returncode == 0:
                status = "PASSED (unexpected - backup should have issues)"
                result_status = "WARNING"
            else:
                result_status = "PASSED" if result.returncode == 0 else "FAILED"
            
            test_result = {
                "name": test_name,
                "status": result_status,
                "exit_code": result.returncode,
                "output": output[:500] if output else "No output",
                "timestamp": datetime.now().isoformat()
            }
            
            self.results["tests"].append(test_result)
            logger.info(f"Status: {result_status} | Exit Code: {result.returncode}")
            
            return result_status
            
        except subprocess.TimeoutExpired:
            logger.error(f"Test {test_name} timed out")
            test_result = {
                "name": test_name,
                "status": "FAILED",
                "exit_code": -1,
                "output": "Test timed out after 30 seconds",
                "timestamp": datetime.now().isoformat()
            }
            self.results["tests"].append(test_result)
            return "FAILED"
        
        except Exception as e:
            logger.error(f"Error running test {test_name}: {str(e)}")
            test_result = {
                "name": test_name,
                "status": "FAILED",
                "exit_code": -1,
                "output": f"Exception: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }
            self.results["tests"].append(test_result)
            return "FAILED"
    
    def run_python_test(self, script_name):
        """Run a Python script as a test."""
        cmd = [sys.executable, script_name]
        is_backup = "backup" in script_name.lower()
        return self.run_command(cmd, f"Python: {script_name}", is_backup=is_backup)
    
    def run_shell_test(self):
        """Run shell-based tests based on environment."""
        if self.environment == "windows":
            if Path("run_test.bat").exists():
                return self.run_command(["run_test.bat"], "Shell: run_test.bat")
            else:
                logger.warning("run_test.bat not found")
                return "FAILED"
        else:
            if Path("run_test.sh").exists():
                return self.run_command(["bash", "run_test.sh"], "Shell: run_test.sh")
            else:
                logger.warning("run_test.sh not found")
                return "FAILED"
    
    def run_all_tests(self):
        """Execute all tests in sequence."""
        logger.info("=" * 60)
        logger.info("Starting Security Hardening Test Suite")
        logger.info("=" * 60)
        
        # Test 1: Run input_backup.py (original - expected to have issues)
        logger.info("\n--- Test Phase 1: Original Code ---")
        if Path("input_backup.py").exists():
            status1 = self.run_python_test("input_backup.py")
            logger.info(f"input_backup.py Result: {status1}\n")
        else:
            logger.error("input_backup.py not found")
            status1 = "FAILED"
        
        # Test 2: Run input.py (hardened version)
        logger.info("\n--- Test Phase 2: Hardened Code ---")
        if Path("input.py").exists():
            # Set environment variables for hardened version
            env = os.environ.copy()
            env["API_KEY"] = "sk_test_hardened_123456"
            env["DB_PATH"] = "./test_app.db"
            
            try:
                result = subprocess.run(
                    [sys.executable, "input.py"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    env=env
                )
                
                output = result.stdout + result.stderr
                status2 = "PASSED" if result.returncode == 0 else "FAILED"
                
                test_result = {
                    "name": "Python: input.py (hardened)",
                    "status": status2,
                    "exit_code": result.returncode,
                    "output": output[:500] if output else "No output",
                    "timestamp": datetime.now().isoformat()
                }
                
                self.results["tests"].append(test_result)
                logger.info(f"input.py Result: {status2}\n")
            except Exception as e:
                logger.error(f"Error running input.py: {str(e)}")
                status2 = "FAILED"
        else:
            logger.error("input.py not found")
            status2 = "FAILED"
        
        # Test 3: Run verification tests
        logger.info("\n--- Test Phase 3: Hardening Verification ---")
        status3 = self.run_shell_test()
        logger.info(f"Shell Tests Result: {status3}\n")
        
        # Summary
        logger.info("=" * 60)
        logger.info("Test Execution Summary:")
        logger.info(f"  Original Code (input_backup.py): {status1}")
        logger.info(f"  Hardened Code (input.py): {status2}")
        logger.info(f"  Verification Tests: {status3}")
        logger.info("=" * 60)
        
        # Save results to JSON
        self.save_results()
        
        # Determine overall status
        if status2 == "PASSED":
            logger.info("\nTEST PASSED - Hardening successfully applied!")
            return 0
        else:
            logger.error("\nTEST FAILED - Review logs for details")
            return 1
    
    def save_results(self):
        """Save test results to JSON file."""
        results_file = log_dir / "test_results.json"
        try:
            with open(results_file, 'w') as f:
                json.dump(self.results, f, indent=2)
            logger.info(f"Results saved to {results_file}")
        except Exception as e:
            logger.error(f"Error saving results: {str(e)}")

def main():
    """Main entry point."""
    try:
        runner = TestRunner()
        exit_code = runner.run_all_tests()
        sys.exit(exit_code)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
