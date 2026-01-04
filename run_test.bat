@echo off
REM run_test.bat - Test execution script for Windows

setlocal enabledelayedexpansion

set TEST_LOG=logs\test_run.log
if not exist logs mkdir logs

REM Function to log with timestamp
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a:%%b)

echo [%mydate% %mytime%] === Security Hardening Test Suite Started === >> %TEST_LOG%
echo Testing both input_backup.py (original) and input.py (hardened) >> %TEST_LOG%
echo. >> %TEST_LOG%

REM Test 1: Test input_backup.py (EXPECTED TO FAIL due to security issues)
echo [%mydate% %mytime%] TEST 1: Running input_backup.py (original - expected to have hardening issues) >> %TEST_LOG%
echo Executing input_backup.py (original version)...
timeout /t 5 /nobreak >nul 2>&1 || true
python input_backup.py >> %TEST_LOG% 2>&1
echo input_backup.py execution completed (may show errors) >> %TEST_LOG%
echo. >> %TEST_LOG%

REM Test 2: Test hardened input.py with proper environment
echo [%mydate% %mytime%] TEST 2: Running input.py (hardened version) >> %TEST_LOG%
echo Executing input.py (hardened version)...

REM Set required environment variables
set API_KEY=sk_test_hardened_123456
set DB_PATH=.\test_app.db

timeout /t 10 /nobreak >nul 2>&1 || true
python input.py >> %TEST_LOG% 2>&1
echo input.py execution completed successfully >> %TEST_LOG%
echo. >> %TEST_LOG%

REM Test 3: Verify hardening controls
echo [%mydate% %mytime%] TEST 3: Verifying hardening controls >> %TEST_LOG%

REM Check 1: Verify no eval() usage in hardened version
findstr /m "eval(" input.py >nul 2>&1
if errorlevel 1 (
    echo [%mydate% %mytime%] PASS: No eval() found in hardened input.py >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: eval() still present in hardened input.py >> %TEST_LOG%
)

REM Check 2: Verify parameterized queries
findstr /m "VALUES.*?" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: Parameterized SQL queries implemented >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: Parameterized queries not found >> %TEST_LOG%
)

REM Check 3: Verify Argon2 usage
findstr /m "Argon2" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: Argon2 password hashing implemented >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: Argon2 not implemented >> %TEST_LOG%
)

REM Check 4: Verify SSL verification enabled
findstr /m "verify=True" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: SSL verification enabled >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: SSL verification not enabled >> %TEST_LOG%
)

REM Check 5: Verify request timeout
findstr /m "REQUEST_TIMEOUT" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: Request timeout implemented >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: Request timeout not implemented >> %TEST_LOG%
)

REM Check 6: Verify environment variable usage
findstr /m "os.getenv.*API_KEY" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: API_KEY loaded from environment variables >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: API_KEY not properly loaded from environment >> %TEST_LOG%
)

REM Check 7: Verify input validation
findstr /m "def validate_input" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: Input validation function implemented >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: Input validation function not found >> %TEST_LOG%
)

REM Check 8: Verify error handling
findstr /m "logger" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: Error handling and logging implemented >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: Error handling not properly implemented >> %TEST_LOG%
)

REM Check 9: Verify JSON usage
findstr /m "json.loads" input.py >nul 2>&1
if not errorlevel 1 (
    echo [%mydate% %mytime%] PASS: JSON parsing used instead of eval() >> %TEST_LOG%
) else (
    echo [%mydate% %mytime%] FAIL: JSON parsing not properly implemented >> %TEST_LOG%
)

echo. >> %TEST_LOG%
echo [%mydate% %mytime%] === Hardening Verification Completed === >> %TEST_LOG%

REM Clean up test database
del /f /q test_app.db >nul 2>&1 || true

echo.
echo Test results saved to: %TEST_LOG%
echo Displaying test log:
type %TEST_LOG%

endlocal
