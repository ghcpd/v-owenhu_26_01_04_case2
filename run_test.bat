@echo off
REM Run hardening-aware tests (Windows)
python auto_test.py --target input_backup.py
set RC_BACKUP=%ERRORLEVEL%
python auto_test.py --target input.py
set RC_HARDENED=%ERRORLEVEL%
echo backup rc=%RC_BACKUP% hardened rc=%RC_HARDENED%
IF %RC_BACKUP% NEQ 0 IF %RC_HARDENED% EQU 0 (
  echo TEST SUITE: OK (backup failed as expected; hardened passed)
  exit /b 0
) ELSE (
  echo TEST SUITE: FAILED (unexpected results)
  exit /b 2
)
