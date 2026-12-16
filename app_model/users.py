"""Registration and login with bcrypt password hashes.

Hashing is one-way, unlike encryption. bcrypt generates a random salt through
gensalt(), so equal passwords receive different hashes. checkpw hashes the
login candidate using the stored salt and compares it safely. Plain passwords
must never be stored because a database leak would expose every account.
"""
import sqlite3
import re
import bcrypt


class AuthService:
    """Validate accounts and keep all password handling in one place."""

    MAX_BCRYPT_BYTES = 72

    def __init__(self, database_manager):
        self.database_manager = database_manager

    @staticmethod
    def _valid_username(username: str) -> bool:
        return bool(re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username))

    def register(self, username: str, password: str, confirmation: str):
        username = username.strip()
        if not self._valid_username(username):
            return False, "Username must be 3-30 letters, numbers, dots, hyphens or underscores."
        if password != confirmation:
            return False, "Passwords do not match."
        if len(password) < 10:
            return False, "Password must be at least 10 characters."
        if len(password.encode("utf-8")) > self.MAX_BCRYPT_BYTES:
            return False, "Password is too long for bcrypt (maximum 72 UTF-8 bytes)."
        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        try:
            with self.database_manager.connect() as connection:
                connection.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, password_hash),
                )
            return True, "Registration successful. You can now log in."
        except sqlite3.IntegrityError:
            return False, "That username is already taken."

    def authenticate(self, username: str, password: str):
        with self.database_manager.connect() as connection:
            user = connection.execute(
                "SELECT id, username, password_hash FROM users WHERE username = ?", (username.strip(),)
            ).fetchone()
        if user and len(password.encode("utf-8")) <= self.MAX_BCRYPT_BYTES and bcrypt.checkpw(
            password.encode("utf-8"), user["password_hash"].encode("utf-8")
        ):
            return True, "Welcome back.", {"id": user["id"], "username": user["username"]}
        return False, "Incorrect username or password.", None
