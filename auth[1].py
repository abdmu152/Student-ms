"""Authentication and password hashing utilities."""
import hashlib
import json
import os

from config import PASSWORD_FILE

USERS = {}


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        100_000,
    ).hex()


def save_password(username, password):
    salt = os.urandom(16).hex()
    USERS[username] = (salt, hash_password(password, salt))
    PASSWORD_FILE.write_text(json.dumps(USERS), encoding="utf-8")


def load_users():
    if PASSWORD_FILE.exists():
        USERS.update(json.loads(PASSWORD_FILE.read_text(encoding="utf-8")))
    else:
        save_password("admin", "admin123")


def check_login(username, password):
    username = username.strip().lower()
    if username not in USERS:
        return False
    salt, saved = USERS[username]
    return hash_password(password, salt) == saved


def change_password(username, current, new, confirm):
    if not check_login(username, current):
        raise ValueError("Current password is wrong.")
    if len(new) < 6:
        raise ValueError("New password needs at least 6 characters.")
    if new != confirm:
        raise ValueError("New passwords do not match.")
    save_password(username, new)
    return "Password changed."


load_users()
