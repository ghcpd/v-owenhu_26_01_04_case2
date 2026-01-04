import os
import sqlite3
import hashlib
import requests
import tempfile
import stat
import json
import logging
import secrets

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

API_KEY = os.getenv("API_KEY", "sk_test_123456")  # Get from env, fallback for testing
DB_PATH = os.path.join(tempfile.gettempdir(), "app.db")

def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)")
        conn.commit()
        logging.info("Database initialized successfully.")
    except sqlite3.Error as e:
        logging.error(f"Database initialization failed: {e}")
        raise
    finally:
        if conn:
            conn.close()

def add_user(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Invalid name provided")
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
        logging.info(f"User '{name}' added successfully.")
    except sqlite3.Error as e:
        logging.error(f"Failed to add user '{name}': {e}")
        raise
    finally:
        if conn:
            conn.close()

def hash_password(pw):
    if not isinstance(pw, str) or len(pw) < 8:
        raise ValueError("Password must be a string of at least 8 characters")
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256((salt + pw).encode()).hexdigest()
    return f"{salt}:{hashed}"

def fetch_data(url):
    if not isinstance(url, str) or not url.startswith("https://"):
        raise ValueError("Invalid URL provided")
    try:
        response = requests.get(url, headers={"Authorization": API_KEY}, verify=True, timeout=10)
        response.raise_for_status()
        logging.info(f"Data fetched from {url}")
        return response.text
    except requests.RequestException as e:
        logging.error(f"Failed to fetch data from {url}: {e}")
        raise

def load_config(cfg):
    if not isinstance(cfg, str):
        raise ValueError("Config must be a string")
    try:
        config = json.loads(cfg)
        logging.info("Config loaded successfully")
        return config
    except json.JSONDecodeError as e:
        logging.error(f"Failed to load config: {e}")
        raise

def write_temp(data):
    if not isinstance(data, str):
        raise ValueError("Data must be a string")
    try:
        fd, path = tempfile.mkstemp()
        os.write(fd, data.encode())
        os.close(fd)
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)  # Owner read/write only
        logging.info(f"Temporary file written to {path}")
        return path
    except OSError as e:
        logging.error(f"Failed to write temp file: {e}")
        raise

if __name__ == "__main__":
    try:
        init_db()
        add_user("admin")
        print(hash_password("password"))
        print(fetch_data("https://httpbin.org/get"))  # Use a real test URL
        print(load_config('{"debug": true}'))
        print(write_temp("secret"))
    except Exception as e:
        logging.error(f"Application error: {e}")
        exit(1)
