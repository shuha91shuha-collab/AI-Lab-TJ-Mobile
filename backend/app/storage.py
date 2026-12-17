import os
import sqlite3
import uuid
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
SQLITE_PATH = os.getenv("DATABASE_PATH", "/tmp/ai_assistant_tj.sqlite3")

def _connect():
    if DATABASE_URL:
        import psycopg2
        return psycopg2.connect(DATABASE_URL, sslmode="require")
    Path(SQLITE_PATH).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(SQLITE_PATH)

def init_db():
    with _connect() as db:
        with db.cursor() if DATABASE_URL else _nullcontext(db) as cur:
            if DATABASE_URL:
                cur.execute("""CREATE TABLE IF NOT EXISTS messages (
                    id BIGSERIAL PRIMARY KEY, conversation_id TEXT NOT NULL,
                    user_id TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP)""")
                cur.execute("CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, user_id, id)")
            else:
                cur.execute("""CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL,
                    user_id TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
                cur.execute("CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, user_id, id)")

class _nullcontext:
    def __init__(self, value): self.value = value
    def __enter__(self): return self.value.cursor()
    def __exit__(self, *args): return False

def new_conversation_id():
    return str(uuid.uuid4())

def add_message(cid, uid, role, content):
    with _connect() as db:
        with db.cursor() if DATABASE_URL else _nullcontext(db) as cur:
            placeholder = "%s" if DATABASE_URL else "?"
            cur.execute(f"INSERT INTO messages(conversation_id,user_id,role,content) VALUES({placeholder},{placeholder},{placeholder},{placeholder})", (cid, uid, role, content))

def get_history(cid, uid, limit=16):
    with _connect() as db:
        with db.cursor() if DATABASE_URL else _nullcontext(db) as cur:
            placeholder = "%s" if DATABASE_URL else "?"
            cur.execute(f"SELECT role,content FROM messages WHERE conversation_id={placeholder} AND user_id={placeholder} ORDER BY id DESC LIMIT {int(limit)}", (cid, uid))
            rows = cur.fetchall()
    if DATABASE_URL:
        return [{"role": r[0], "content": r[1]} for r in reversed(rows)]
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]
