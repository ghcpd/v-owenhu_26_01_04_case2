@echo off
setlocal enabledelayedexpansion
if not exist logs mkdir logs

echo Running input_backup.py > logs\backup_run.log
python input_backup.py >> logs\backup_run.log 2>&1 || echo input_backup had non-zero exit code

echo Running input.py > logs\hardened_run.log
python input.py >> logs\hardened_run.log 2>&1 || (echo input.py had non-zero exit code & exit /b 1)

python function_tests.py > logs\function_tests.log 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo function_tests.py reported failures (exit %ERRORLEVEL%)
    exit /b %ERRORLEVEL%
)

endlocal