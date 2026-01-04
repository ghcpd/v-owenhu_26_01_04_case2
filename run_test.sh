#!/usr/bin/env bash
set -euo pipefail

echo "Running tests: input_backup.py (expected to FAIL) and input.py (expected to PASS)"

python - <<'PY'
import re,sys
s=open('input_backup.py','r',encoding='utf-8').read()
checks=[('md5', 'uses MD5 hashing'),('eval\(', 'uses eval()'),('verify=False','disables TLS verification'),('API_KEY\s*=','hardcoded API key'),('/tmp/app.db','hardcoded DB_PATH'),('S_IRWXG','world/group writable file perms')]
failed=False
for pat,msg in checks:
    if re.search(pat,s):
        print(f'FOUND insecure pattern in input_backup.py: {msg} (pattern: {pat})')
        failed=True
if not failed:
    print('No insecure patterns found in input_backup.py (unexpected)')
    sys.exit(2)
else:
    print('input_backup.py: detected insecure patterns (expected)')

# Run hardened self-test
print('\nRunning hardened self-test for input.py')
import subprocess
res=subprocess.run([sys.executable,'input.py','--self-test'], capture_output=True, text=True)
print(res.stdout)
print(res.stderr, file=sys.stderr)
if res.returncode!=0:
    print('input.py self-test: FAIL')
    sys.exit(3)
print('input.py self-test: PASS')
PY

echo "All tests completed (backup expected to fail, hardened expected to pass)."