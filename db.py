"""SQLite storage for users and chat history. Passwords are salted + hashed, never stored as plain text."""
import hashlib
import os
import sqlite3

DB_PATH = "study_rag.db"


def _conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt BLOB NOT NULL,
            pw_hash BLOB NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            doc_name TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id))""")


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def create_user(username: str, password: str) -> bool:
    """Return False if the username already exists."""
    salt = os.urandom(16)
    try:
        with _conn() as c:
            c.execute("INSERT INTO users(username, salt, pw_hash) VALUES (?,?,?)",
                      (username, salt, _hash(password, salt)))
        return True
    except sqlite3.IntegrityError:
        return False


def check_user(username: str, password: str):
    """Return the user id if credentials are right, else None."""
    with _conn() as c:
        row = c.execute("SELECT id, salt, pw_hash FROM users WHERE username=?",
                        (username,)).fetchone()
    if row and _hash(password, row[1]) == row[2]:
        return row[0]
    return None


def save_message(user_id: int, doc_name: str, role: str, content: str):
    with _conn() as c:
        c.execute("INSERT INTO messages(user_id, doc_name, role, content) VALUES (?,?,?,?)",
                  (user_id, doc_name, role, content))


def load_messages(user_id: int, doc_name: str) -> list[dict]:
    with _conn() as c:
        rows = c.execute("SELECT role, content FROM messages WHERE user_id=? AND doc_name=? ORDER BY id",
                         (user_id, doc_name)).fetchall()
    return [{"role": r, "content": t} for r, t in rows]


def list_docs(user_id: int) -> list[str]:
    with _conn() as c:
        rows = c.execute("SELECT DISTINCT doc_name FROM messages WHERE user_id=? ORDER BY doc_name",
                         (user_id,)).fetchall()
    return [r[0] for r in rows]


def delete_history(user_id: int, doc_name: str):
    with _conn() as c:
        c.execute("DELETE FROM messages WHERE user_id=? AND doc_name=?", (user_id, doc_name))