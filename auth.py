"""Local accounts. Passwords are never saved: only a salted scrypt hash."""
import hashlib
import hmac
import os
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("garden_users.db")
MAX_FAILS, LOCK_SECONDS = 5, 60


def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY, name TEXT, salt BLOB,"
               " hash BLOB, fails INTEGER DEFAULT 0, locked_until REAL DEFAULT 0)")
    db.execute("CREATE TABLE IF NOT EXISTS progress(email TEXT, level TEXT, PRIMARY KEY(email, level))")
    return db


def hash_password(password, salt):
    # One of the scrypt settings listed in the OWASP Password Storage Cheat Sheet.
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=5, dklen=32)


def clean(email):
    return email.strip().lower()


def sign_up(name, email, password):
    email, name = clean(email), name.strip()[:30]
    if not name:
        return "Please type a nickname."
    if len(email) > 120 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Please type a valid email."
    if not 8 <= len(password) <= 128:
        return "Password must be 8 to 128 characters."
    salt = os.urandom(16)
    try:
        with closing(connect()) as db, db:
            db.execute("INSERT INTO users(email,name,salt,hash) VALUES(?,?,?,?)",
                       (email, name, salt, hash_password(password, salt)))
    except sqlite3.IntegrityError:
        return "This email already has a garden. Please log in."
    return ""


def log_in(email, password):
    """Return (user dict or None, message)."""
    email = clean(email)
    bad = "Email or password is not correct."
    if len(password) > 128:
        return None, bad
    with closing(connect()) as db, db:
        row = db.execute("SELECT name,salt,hash,fails,locked_until FROM users WHERE email=?",
                         (email,)).fetchone()
        if not row:
            return None, bad
        name, salt, saved, fails, locked = row
        if time.time() < locked:
            return None, "Too many tries. Please wait one minute."
        if hmac.compare_digest(saved, hash_password(password, salt)):
            db.execute("UPDATE users SET fails=0, locked_until=0 WHERE email=?", (email,))
            return {"email": email, "name": name}, ""
        fails += 1
        lock = time.time() + LOCK_SECONDS if fails >= MAX_FAILS else 0
        db.execute("UPDATE users SET fails=?, locked_until=? WHERE email=?",
                   (0 if lock else fails, lock, email))
    return None, bad


def load_progress(email):
    with closing(connect()) as db:
        return {r[0] for r in db.execute("SELECT level FROM progress WHERE email=?", (email,))}


def save_level(email, level):
    with closing(connect()) as db, db:
        db.execute("INSERT OR IGNORE INTO progress VALUES(?,?)", (email, level))


def delete_account(email, password):
    user, message = log_in(email, password)
    if not user:
        return message
    with closing(connect()) as db, db:
        db.execute("DELETE FROM progress WHERE email=?", (user["email"],))
        db.execute("DELETE FROM users WHERE email=?", (user["email"],))
    return ""
