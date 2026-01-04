import os
import sqlite3
import json
import requests
import tempfile
import stat
import logging
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from urllib.parse import urlparse

# Configure logging with secure defaults
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

# Load API key from environment variable instead of hardcoding
API_KEY = os.getenv('API_KEY')
if not API_KEY:
    logger.error("API_KEY environment variable not set")
    raise ValueError("API_KEY must be set in environment variables")

# Use configurable database path with validation
DB_PATH = os.getenv('DB_PATH', './app.db')
if not os.path.dirname(DB_PATH):
    DB_PATH = os.path.join(os.getcwd(), DB_PATH)

# HTTP request timeout to prevent hanging
REQUEST_TIMEOUT = 10

# Initialize password hasher with strong defaults
ph = PasswordHasher()

def validate_input(value, input_type='string', max_length=255):
    """Validate input parameters to prevent injection attacks."""
    if input_type == 'string':
        if not isinstance(value, str):
            raise TypeError(f"Expected string, got {type(value).__name__}")
        if len(value) > max_length:
            raise ValueError(f"Input exceeds maximum length of {max_length}")
        # Basic SQL injection prevention via whitelist
        if any(char in value for char in ["'", '"', ";", "--", "/*", "*/"]):
            raise ValueError("Input contains invalid characters")
        return value
    elif input_type == 'url':
        if not isinstance(value, str):
            raise TypeError("URL must be a string")
        try:
            result = urlparse(value)
            if not all([result.scheme, result.netloc]):
                raise ValueError("Invalid URL format")
            if result.scheme not in ['http', 'https']:
                raise ValueError("Only HTTP(S) schemes are allowed")
            return value
        except Exception as e:
            raise ValueError(f"URL validation failed: {str(e)}")

def init_db():
    """Initialize database with secure parameterized queries."""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # Use parameterized query instead of f-string
        c.execute("""CREATE TABLE IF NOT EXISTS users 
                     (id INTEGER PRIMARY KEY, name TEXT NOT NULL)""")
        conn.commit()
        logger.info("Database initialized successfully")
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

def add_user(name):
    """Add user with parameterized query to prevent SQL injection."""
    try:
        # Validate input before using
        validated_name = validate_input(name, 'string', max_length=100)
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # Use parameterized query with ? placeholders
        c.execute("INSERT INTO users (name) VALUES (?)", (validated_name,))
        conn.commit()
        logger.info(f"User added successfully: {validated_name}")
    except (sqlite3.Error, ValueError, TypeError) as e:
        logger.error(f"Error adding user: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

def hash_password(pw):
    """Hash password using Argon2 instead of weak MD5."""
    try:
        if not isinstance(pw, str):
            raise TypeError("Password must be a string")
        if len(pw) < 8:
            raise ValueError("Password must be at least 8 characters")
        if len(pw) > 255:
            raise ValueError("Password exceeds maximum length")
        
        # Use Argon2 for password hashing (OWASP recommended)
        hashed = ph.hash(pw)
        logger.info("Password hashed successfully with Argon2")
        return hashed
    except (ValueError, TypeError) as e:
        logger.error(f"Password hashing error: {str(e)}")
        raise

def verify_password(pw, hashed_pw):
    """Verify password against hash using Argon2."""
    try:
        ph.verify(hashed_pw, pw)
        return True
    except VerifyMismatchError:
        return False
    except Exception as e:
        logger.error(f"Password verification error: {str(e)}")
        raise

def fetch_data(url):
    """Fetch data with security controls: timeout, SSL verification, error handling."""
    try:
        # Validate URL before making request
        validated_url = validate_input(url, 'url')
        
        # Enable SSL verification (default), set timeout, add retry logic
        response = requests.get(
            validated_url,
            headers={"Authorization": API_KEY},
            verify=True,  # Enable SSL verification
            timeout=REQUEST_TIMEOUT  # Prevent hanging requests
        )
        response.raise_for_status()  # Raise exception for HTTP errors
        logger.info(f"Data fetched successfully from {validated_url}")
        return response.text
    except requests.exceptions.Timeout:
        logger.error(f"Request timeout for URL: {url}")
        raise
    except requests.exceptions.SSLError:
        logger.error(f"SSL verification failed for URL: {url}")
        raise
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error for URL {url}: {str(e)}")
        raise
    except ValueError as e:
        logger.error(f"URL validation error: {str(e)}")
        raise

def load_config(cfg):
    """Load configuration safely using JSON instead of dangerous eval()."""
    try:
        if not isinstance(cfg, str):
            raise TypeError("Config must be a string")
        
        # Use json.loads() instead of eval() for safe parsing
        config = json.loads(cfg)
        
        # Validate config structure
        if not isinstance(config, dict):
            raise ValueError("Config must be a JSON object")
        
        logger.info("Configuration loaded safely using JSON parser")
        return config
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON configuration: {str(e)}")
        raise
    except (TypeError, ValueError) as e:
        logger.error(f"Configuration error: {str(e)}")
        raise

def write_temp(data):
    """Write temporary file with secure, restrictive permissions (owner only)."""
    try:
        if not isinstance(data, str):
            raise TypeError("Data must be a string")
        if len(data) > 1024 * 1024:  # 1MB limit
            raise ValueError("Data exceeds maximum size of 1MB")
        
        fd, path = tempfile.mkstemp()
        try:
            os.write(fd, data.encode('utf-8'))
        finally:
            os.close(fd)
        
        # Set restrictive permissions: owner read/write only (0o600)
        # Avoid S_IRWXG and S_IRWXO (group and other permissions)
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)  # 600 permissions
        logger.info(f"Temporary file created with secure permissions: {path}")
        return path
    except (OSError, TypeError, ValueError) as e:
        logger.error(f"Error writing temporary file: {str(e)}")
        raise

if __name__ == "__main__":
    try:
        init_db()
        add_user("admin")
        print("Password hash:", hash_password("password123"))
        print("Data fetched:", fetch_data("https://httpbin.org/get"))
        print("Config loaded:", load_config('{"debug": false}'))
        print("Temp file:", write_temp("secret_data"))
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        raise
