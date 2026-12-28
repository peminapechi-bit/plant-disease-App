"""SQLite connection management and schema initialization."""

import os
import sqlite3
from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from settings import DATABASE_PATH


def now():
    """Return a timezone-aware ISO timestamp suitable for database records."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def db():
    """Create a SQLite connection with row access and foreign keys enabled."""
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def hash_password(password):
    return generate_password_hash(password)


def check_password(password, encoded):
    try:
        return check_password_hash(encoded, password)
    except (TypeError, ValueError):
        return False


def init_db():
    """Create application tables and seed only explicitly configured accounts."""
    connection = db()
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            last_seen TEXT
        );
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            image_name TEXT,
            image_path TEXT,
            language TEXT NOT NULL,
            question TEXT,
            result_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            title TEXT DEFAULT 'Plant care chat',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(chat_id) REFERENCES chats(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS weather_searches (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            location TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            result_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            name TEXT NOT NULL,
            rating INTEGER NOT NULL,
            title TEXT NOT NULL,
            review TEXT NOT NULL,
            category TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            rating INTEGER NOT NULL,
            title TEXT NOT NULL,
            review TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
        );
        CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id);
        """
    )

    bootstrap_accounts = (
        (
            os.getenv("USER_USERNAME", "").strip(),
            os.getenv("USER_PASSWORD", ""),
            0,
        ),
        (
            os.getenv("ADMIN_USERNAME", "").strip(),
            os.getenv("ADMIN_PASSWORD", ""),
            1,
        ),
    )
    reset_existing_passwords = (
        os.getenv("RESET_ACCOUNT_PASSWORDS", "").lower() in {"1", "true", "yes"}
    )
    for username, password, is_admin in bootstrap_accounts:
        if (
            not username
            or not password
            or password.lower().startswith(("replace-", "change-me"))
        ):
            continue
        existing = connection.execute(
            "SELECT id, password_hash FROM users WHERE LOWER(username) = LOWER(?)",
            (username,),
        ).fetchone()
        if existing:
            if reset_existing_passwords and not check_password(
                password, existing["password_hash"]
            ):
                connection.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (hash_password(password), existing["id"]),
                )
            continue
        connection.execute(
            """
            INSERT INTO users(username, password_hash, is_admin, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (username, hash_password(password), is_admin, now()),
        )

    connection.commit()
    connection.close()


def save_record(table, fields, values):
    """Insert a record into an internal table and return its generated id."""
    connection = db()
    marks = ",".join("?" for _ in fields)
    cursor = connection.execute(
        f"INSERT INTO {table}({','.join(fields)}) VALUES({marks})",
        values,
    )
    connection.commit()
    record_id = cursor.lastrowid
    connection.close()
    return record_id
