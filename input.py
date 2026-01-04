"""Hardened application entrypoints — defensive-by-default.

Improvements:
- No hard-coded secrets (read from environment)
- Parameterized SQL and safe DB path with restrictive permissions
- Strong password hashing (PBKDF2-HMAC-SHA256) with salt
- Safe config parsing (JSON/ast.literal_eval) with size limits
- Secure temporary files (0600) and size limits
- Network calls validate URLs, enforce timeouts and TLS verification
- Input validation, explicit errors, and logging
"""
from __future__ import annotations

import ast
import errno
import hashlib
import json
import logging
import os
import sqlite3
import tempfile
import secrets
import stat
from typing import Any, Dict
from urllib.parse import urlparse

try:
    import requests
    from requests import RequestException
except Exception:  # pragma: no cover - handled in runtime checks
    requests = None
    RequestException = Exception

# Configuration (secure defaults)
APP_NAME = "secure_app"
DB_PATH = os.environ.get("APP_DB_PATH") or os.path.join(os.path.dirname(__file__), "data", "app.db")
API_KEY = os.environ.get("APP_API_KEY")  # must be provided at runtime — no hard-coded default

# Hardening constants
MAX_CONFIG_SIZE = 10_000
MAX_TEMP_SIZE = 32 * 1024  # 32 KiB
PBKDF2_ITERATIONS = 100_000

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(APP_NAME)


def _ensure_data_dir(path: str) -> None:
    d = os.path.dirname(path)
    if not os.path.exists(d):
        os.makedirs(d, mode=0o700, exist_ok=True)
    else:
        # ensure directory is not world-writable
        try:
            st = os.stat(d)
            if st.st_mode & 0o077:
                os.chmod(d, st.st_mode & ~0o077)
        except OSError:
            pass


def get_db_connection(path: str = None) -> sqlite3.Connection:
    path = path or DB_PATH
    _ensure_data_dir(path)
    conn = sqlite3.connect(path, timeout=5, detect_types=sqlite3.PARSE_DECLTYPES)
    return conn


def init_db(path: str = None) -> None:
    """Create the users table with safe schema and enforce file permissions."""
    conn = get_db_connection(path)
    try:
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()
    # ensure DB file permissions are restrictive
    try:
        os.chmod(path or DB_PATH, 0o600)
    except OSError:
        # best-effort
        logger.debug("unable to chmod DB file, continuing")


def add_user(name: str, path: str = None) -> None:
    """Add a user using parameterized SQL and input validation."""
    if not isinstance(name, str) or not (1 <= len(name) <= 256):
        raise ValueError("invalid user name")
    conn = get_db_connection(path)
    try:
        c = conn.cursor()
        c.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
    finally:
        conn.close()


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random salt.

    Returned format: pbkdf2_sha256$iterations$salt_hex$hash_hex
    """
    if not isinstance(password, str) or len(password) == 0:
        raise ValueError("password must be a non-empty string")
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iters_s, salt_hex, hash_hex = stored.split("$")
        if not algo.startswith("pbkdf2_sha256"):
            return False
        iters = int(iters_s)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iters)
        return secrets.compare_digest(dk, expected)
    except Exception:
        return False


def _validate_url(url: str) -> None:
    if not isinstance(url, str):
        raise ValueError("url must be a string")
    parts = urlparse(url)
    if parts.scheme not in ("https", "http"):
        raise ValueError("unsupported URL scheme")
    if not parts.netloc:
        raise ValueError("invalid URL")


def fetch_data(url: str, api_key: str | None = None, timeout: float = 5.0) -> str:
    """Fetch data with TLS verification, timeout and minimal validation.

    For environments without `requests` the function raises a clear error.
    """
    if requests is None:
        raise RuntimeError("requests library is required to fetch remote data")
    _validate_url(url)
    api_key = api_key or API_KEY
    if not api_key:
        raise RuntimeError("API key not configured")
    try:
        r = requests.get(url, headers={"Authorization": api_key}, timeout=timeout, verify=True)
        r.raise_for_status()
        return r.text
    except RequestException as exc:
        logger.warning("fetch failed: %s", exc)
        raise


def load_config(cfg: str) -> Dict[str, Any]:
    """Safely parse configuration strings. Accept JSON or Python literals only.

    Rejects arbitrary code execution.
    """
    if not isinstance(cfg, str):
        raise TypeError("cfg must be a string")
    if len(cfg) > MAX_CONFIG_SIZE:
        raise ValueError("config too large")
    # try JSON first (recommended)
    try:
        return json.loads(cfg)
    except json.JSONDecodeError:
        # safe Python literal fallback (no eval)
        try:
            val = ast.literal_eval(cfg)
            if not isinstance(val, dict):
                raise ValueError("config must be a mapping")
            return val
        except Exception as exc:  # explicit and limited
            raise ValueError("invalid configuration format") from exc


def write_temp(data: str) -> str:
    """Write data to a secure temporary file (0600) with a size limit."""
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    if len(data.encode()) > MAX_TEMP_SIZE:
        raise ValueError("data too large")
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write(data)
        path = f.name
    os.chmod(path, 0o600)
    return path


# Small helper used by tests / callers
def _has_insecure_patterns(source: str) -> Dict[str, bool]:
    return {
        "uses_eval": "eval(" in source,
        "hardcoded_api_key": "API_KEY = \"" in source,
        "verify_false": "verify=False" in source,
        "md5_password": "hashlib.md5" in source,
        "world_writable_tmp": "S_IRWXO" in source or "0o777" in source,
    }


if __name__ == "__main__":
    # Demonstrate safe defaults while avoiding network calls by default
    TEST_MODE = os.environ.get("TEST_MODE") == "1"
    init_db()
    add_user("admin")
    pw = hash_password("password")
    print(pw)
    print("password verified:", verify_password("password", pw))
    if TEST_MODE:
        # safe, local-only demonstrations for CI/tests
        print(load_config('{"debug": true}'))
        print(write_temp("secret"))
    else:
        # avoid making network calls unless explicitly allowed
        if os.environ.get("ALLOW_NETWORK") == "1":
            try:
                print(fetch_data("https://example.com"))
            except Exception:
                logger.info("network fetch skipped or failed")
        else:
            logger.info("network calls disabled by default")
