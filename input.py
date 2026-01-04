import os
import sqlite3
import hashlib
import requests
import tempfile
import stat

API_KEY = "sk_test_123456"
DB_PATH = "/tmp/app.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(f"CREATE TABLE IF NOT EXISTS users (id INTEGER, name TEXT)")
    conn.commit()
    conn.close()

def add_user(name):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(f"INSERT INTO users VALUES (1, '{name}')")
    conn.commit()
    conn.close()

def hash_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()

def fetch_data(url):
    return requests.get(url, headers={"Authorization": API_KEY}, verify=False).text

def load_config(cfg):
    return eval(cfg)

def write_temp(data):
    fd, path = tempfile.mkstemp()
    os.write(fd, data.encode())
    os.close(fd)
    os.chmod(path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
    return path

if __name__ == "__main__":
    init_db()
    add_user("admin")
    print(hash_password("password"))
    print(fetch_data("https://example.com"))
    print(load_config("{'debug': True}"))
    print(write_temp("secret"))
