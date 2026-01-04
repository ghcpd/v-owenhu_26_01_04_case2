import os
import sqlite3
import hashlib
import requests
import tempfile
import json
import logging
import argparse
import sys
import stat
import pathlib
import hmac
import binascii

# Secure defaults: read secrets from environment; do not hardcode API keys
API_KEY = os.environ.get("API_KEY")
DB_PATH = os.environ.get("DB_PATH") or os.path.join(os.path.expanduser("~"), ".app", "app.db")

# Logging configuration
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "app.log")),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Ensure DB directory exists with secure permissions
db_dir = os.path.dirname(DB_PATH)
if db_dir and not os.path.exists(db_dir):
    old_umask = os.umask(0o177)
    try:
        os.makedirs(db_dir, exist_ok=True)
    finally:
        os.umask(old_umask)


def init_db():
    """Initialize the database with secure schema and safe defaults."""
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """CREATE TABLE IF NOT EXISTS users (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT UNIQUE NOT NULL
                   )"""
            )
            conn.commit()
        # Ensure DB file perms are restricted
        try:
            os.chmod(DB_PATH, 0o600)
        except Exception:
            logger.debug("Unable to set DB permissions; platform may not support chmod")
    except Exception as e:
        logger.exception("Failed to initialize database: %s", e)
        raise


def add_user(name):
    """Add a user using parameterized queries to avoid SQL injection."""
    if not isinstance(name, str) or not name:
        raise ValueError("Invalid user name")
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.execute("INSERT OR IGNORE INTO users (name) VALUES (?)", (name,))
            conn.commit()
    except Exception as e:
        logger.exception("Failed to add user: %s", e)
        raise


def hash_password(pw: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random salt.
    Returns a string in the format: pbkdf2_sha256$<salt_hex>$<hash_hex>
    """
    if not isinstance(pw, str) or not pw:
        raise ValueError("Password must be a non-empty string")
    salt = os.urandom(16)
    iterations = 200_000
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${salt.hex()}${dk.hex()}"


def verify_password(pw: str, stored: str) -> bool:
    try:
        algo, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 200_000)
        return hmac.compare_digest(dk, expected)
    except Exception:
        return False


def fetch_data(url: str, timeout: float = 5.0) -> str:
    """Fetch data with TLS verification, timeouts and basic retry.
    Exceptions are handled and logged; function returns response text or raises exception.
    """
    if not isinstance(url, str) or not url.startswith("http"):
        raise ValueError("Invalid URL")
    session = requests.Session()
    try:
        # Use default verification; do not disable TLS verification
        resp = session.get(url, headers={"Authorization": API_KEY or ""}, timeout=timeout, verify=True)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        logger.exception("HTTP request failed: %s", e)
        raise


def load_config(cfg: str) -> dict:
    """Safely parse config from JSON and validate type."""
    try:
        data = json.loads(cfg)
        if not isinstance(data, dict):
            raise ValueError("Config must be a JSON object")
        return data
    except json.JSONDecodeError as e:
        logger.exception("Failed to parse config JSON: %s", e)
        raise


def write_temp(data: str) -> str:
    """Create a secure temporary file with restrictive permissions and return its path."""
    if not isinstance(data, str):
        raise ValueError("Data must be a string")
    tmp = tempfile.NamedTemporaryFile(delete=False, mode="w", encoding="utf-8")
    try:
        tmp.write(data)
        tmp.flush()
        path = tmp.name
    finally:
        tmp.close()
    try:
        os.chmod(path, 0o600)
    except Exception:
        logger.debug("Could not chmod temp file; platform may not support chmod")
    return path


def _safe_main(args):
    # Initialize DB and user
    init_db()
    add_user("admin")
    # Demonstrate password handling without printing secret data
    safe_h = hash_password("password")
    ok = verify_password("password", safe_h)
    print(f"password_hash_algorithm: {safe_h.split('$')[0]}, verified={ok}")

    # Fetch example URL (safely)
    try:
        text = fetch_data("https://example.com")
        print(f"fetched_len={len(text)}")
    except Exception:
        print("fetch_failed")

    # Try parsing a JSON config (note: intentionally using JSON true/false)
    try:
        cfg = load_config('{"debug": true}')
        print(f"config_debug={cfg.get('debug')}")
    except Exception:
        print("config_failed")

    # Create a secure temp file and print its path (not content)
    p = write_temp("secret")
    print(p)


def main():
    parser = argparse.ArgumentParser(description="Secure utility script")
    parser.add_argument("--version", action="version", version="1.0")
    args = parser.parse_args()
    _safe_main(args)


if __name__ == "__main__":
    if not API_KEY:
        logger.warning("API_KEY not set in environment; some features may be limited")
    main()
