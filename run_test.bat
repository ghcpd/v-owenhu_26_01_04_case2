@echo off

echo Running tests...

REM Test input_backup.py - expected to fail
echo Testing input_backup.py...
python input_backup.py
if %errorlevel% equ 0 (
    echo ERROR: input_backup.py should have failed
    exit /b 1
) else (
    echo input_backup.py failed as expected
)

REM Test input.py - expected to pass
echo Testing input.py...
python input.py
if %errorlevel% neq 0 (
    echo ERROR: input.py should have passed
    exit /b 1
) else (
    echo input.py passed
)

echo All tests completed successfully