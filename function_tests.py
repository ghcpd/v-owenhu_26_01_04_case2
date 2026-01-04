#!/usr/bin/env python3
import importlib
import os
import sys

results = []
for module_name, expect in [("input_backup", False), ("input", True)]:
    try:
        m = importlib.import_module(module_name)
    except Exception as e:
        print(f"IMPORT FAIL {module_name}: {e}")
        results.append((module_name, False))
        continue
    # Test 1: load_config should accept JSON with true/false
    try:
        cfg = '{"debug": true}'
        cfg_parsed = m.load_config(cfg)
        cfg_ok = isinstance(cfg_parsed, dict) and cfg_parsed.get('debug') is True
    except Exception as e:
        print(f"{module_name}: load_config failed: {e}")
        cfg_ok = False
    # Test 2: write_temp should create file with 0o600 or equivalent
    try:
        p = m.write_temp('secret_data')
        mode = os.stat(p).st_mode & 0o777
        perm_ok = (mode & 0o600) == 0o600
    except Exception as e:
        print(f"{module_name}: write_temp failed: {e}")
        perm_ok = False
    # Test 3: hash_password should not use plain MD5 value for 'password'
    try:
        h = m.hash_password('password')
        md5_value = '5f4dcc3b5aa765d61d8327deb882cf99'
        not_md5 = md5_value not in h
    except Exception as e:
        print(f"{module_name}: hash_password failed: {e}")
        not_md5 = False

    all_ok = cfg_ok and perm_ok and not_md5
    print(f"{module_name}: cfg_ok={cfg_ok}, perm_ok={perm_ok}, not_md5={not_md5} => overall={all_ok}")
    results.append((module_name, all_ok))

backup_ok = dict(results).get('input_backup', False)
hardened_ok = dict(results).get('input', False)

if backup_ok:
    print('ERROR: input_backup unexpectedly passed the hardening tests')
    sys.exit(10)
else:
    print('input_backup failed hardening tests as expected')

if hardened_ok:
    print('input.py passed hardening tests')
    sys.exit(0)
else:
    print('ERROR: input.py failed hardening tests')
    sys.exit(11)
