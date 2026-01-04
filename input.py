import os
import sqlite3
import hashlib
import hmac
import json
import logging
import tempfile
import stat
from typing import Any, Dict
from urllib.parse import urlparse

import requests

# Secure defaults: read sensitive configuration from environment
API_KEY = os.getenv("APP_API_KEY")  # must be set in production
DB_PATH = os.getenv("APP_DB_PATH") or os.path.join(tempfile.gettempdir(), "app.db")

# Logging (do not log secrets)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Password hashing parameters
_PBKDF2_ROUNDS = 200_000
_SALT_BYTES = 16


def init_db(path: str = None) -> None:
    """Initialize SQLite database with secure schema and file permissions."""
    db = path or DB_PATH
    # Ensure directory exists
    os.makedirs(os.path.dirname(db), exist_ok=True)

    conn = sqlite3.connect(db, detect_types=sqlite3.PARSE_DECLTYPES)
    try:
        c = conn.cursor()
        # use a proper primary key and store password hash (if needed)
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

    # Restrict file permissions where supported (POSIX)
    try:
        os.chmod(db, stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        # Not all platforms support chmod in the same way; ignore failures
        logger.debug("Could not set strict DB file permissions; platform may not support chmod.")


def add_user(name: str, path: str = None) -> None:
    """Add a user using parameterized SQL and input validation."""
    if not isinstance(name, str) or not (1 <= len(name) <= 100):
        raise ValueError("name must be a string between 1 and 100 characters")

    db = path or DB_PATH
    conn = sqlite3.connect(db)
    try:
        c = conn.cursor()
        c.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
    finally:
        conn.close()


def hash_password(password: str) -> str:
    """Hash a password with PBKDF2-HMAC-SHA256 and a random salt.

    Returns a string in the format: pbkdf2_sha256$iterations$salt_hex$hash_hex
    """
    if not isinstance(password, str) or password == "":
        raise ValueError("password must be a non-empty string")

    salt = os.urandom(_SALT_BYTES)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ROUNDS)
    return f"pbkdf2_sha256${_PBKDF2_ROUNDS}${salt.hex()}${dk.hex()}"


def verify_password(stored: str, password: str) -> bool:
    try:
        algo, rounds_s, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        rounds = int(rounds_s)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, rounds)
        return hmac.compare_digest(dk, expected)
    except Exception:
        return False


def fetch_data(url: str, timeout: float = 5.0) -> str:
    """Fetch remote data with TLS verification, timeout and basic URL validation."""
    if not isinstance(url, str) or len(url) > 2000:
        raise ValueError("invalid url")

    parsed = urlparse(url)
    if parsed.scheme.lower() != "https":
        raise ValueError("only https:// URLs are allowed")

    if API_KEY is None:
        logger.warning("API_KEY not set in environment; request will not include authorization header")
        headers = {}
    else:
        headers = {"Authorization": f"Bearer {API_KEY}"}

    resp = requests.get(url, headers=headers, timeout=timeout, verify=True)
    resp.raise_for_status()
    return resp.text


def load_config(cfg: Any) -> Dict[str, Any]:
    """Safely parse configuration from a JSON string or dict.

    Rejects arbitrary code execution (no eval).
    """
    if isinstance(cfg, dict):
        return cfg
    if not isinstance(cfg, str):
        raise ValueError("cfg must be a JSON string or dict")

    try:
        parsed = json.loads(cfg)
    except json.JSONDecodeError as e:
        raise ValueError("invalid JSON for configuration") from e

    if not isinstance(parsed, dict):
        raise ValueError("configuration must be a JSON object")

    # Optionally validate allowed keys here
    return parsed


def write_temp(data: str, max_size: int = 10_000) -> str:
    """Write `data` to a temp file with restrictive permissions (owner-only).

    Rejects very large inputs and ensures least privilege file mode.
    """
    if not isinstance(data, str):
        raise ValueError("data must be a string")
    if len(data) > max_size:
        raise ValueError("data exceeds maximum allowed size")

    tf = tempfile.NamedTemporaryFile(mode="w", delete=False, encoding="utf-8")
    try:
        tf.write(data)
        tf.flush()
        path = tf.name
    finally:
        tf.close()

    # Restrict permissions on POSIX systems
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        logger.debug("Could not restrict temp file permissions; platform may not support chmod.")

    return path


def _self_test() -> bool:
    """Run internal checks showing that hardening is effective.

    Returns True if all checks pass.
    """
    ok = True

    # Test password hashing
    try:
        h = hash_password("password")
        if not h.startswith("pbkdf2_sha256$") or not verify_password(h, "password"):
            logger.error("password hashing/verifying failed")
            ok = False
    except Exception as e:
        logger.exception("password self-test failed: %s", e)
        ok = False

    # Test config loader rejects code
    try:
        cfg = load_config('{"debug": true}')
        if cfg.get("debug") is not True:
            logger.error("load_config returned unexpected value")
            ok = False
        try:
            load_config("__import__('os').system('echo vulnerable')")
            logger.error("load_config allowed code execution")
            ok = False
        except ValueError:
            pass
    except Exception as e:
        logger.exception("config self-test failed: %s", e)
        ok = False

    # Test URL validation
    try:
        try:
            fetch_data("http://example.com", timeout=0.1)
            logger.error("fetch_data allowed non-HTTPS URL")
            ok = False
        except ValueError:
            pass
    except Exception as e:
        logger.exception("fetch_data self-test failed: %s", e)
        ok = False

    return ok


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Hardened utilities for the sample app")
    parser.add_argument("--self-test", action="store_true", help="run internal hardening self-tests and exit")
    args = parser.parse_args()

    if args.self_test:
        success = _self_test()
        if success:
            logger.info("SELF-TEST: PASS")
            raise SystemExit(0)
        else:
            logger.error("SELF-TEST: FAIL")
            raise SystemExit(2)

    # Example safe runtime behavior
    try:
        init_db()
        add_user("admin")
        logger.info("Setup complete (hardened)")
    except Exception as e:
        logger.exception("startup failed: %s", e)
        raise SystemExit(1)
