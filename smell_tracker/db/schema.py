import sqlite3
from smell_tracker.config import DB_PATH

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS releases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tag_name TEXT NOT NULL UNIQUE,
    commit_hash TEXT,
    released_at TEXT
);

CREATE TABLE IF NOT EXISTS smells (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    release_id INTEGER NOT NULL,
    sonar_issue_key TEXT,
    rule_id TEXT NOT NULL,
    severity TEXT,
    file_path TEXT NOT NULL,
    line INTEGER,
    message TEXT,
    effort TEXT,
    debt TEXT,
    creation_date TEXT,
    update_date TEXT,
    tags TEXT,
    FOREIGN KEY (release_id) REFERENCES releases(id)
);

CREATE TABLE IF NOT EXISTS smell_instances (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    instance_key TEXT NOT NULL UNIQUE,
    rule_id TEXT NOT NULL,
    file_path TEXT NOT NULL,
    first_release_id INTEGER,
    last_release_id INTEGER,
    status TEXT DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS smell_occurrences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    instance_id INTEGER NOT NULL,
    smell_id INTEGER NOT NULL,
    release_id INTEGER NOT NULL,
    occurrence_order INTEGER,
    FOREIGN KEY (instance_id) REFERENCES smell_instances(id),
    FOREIGN KEY (smell_id) REFERENCES smells(id),
    FOREIGN KEY (release_id) REFERENCES releases(id)
);
"""

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
        
def reset_database():
    with get_conn() as conn:
        conn.execute("DELETE FROM smell_occurrences")
        conn.execute("DELETE FROM smell_instances")
        conn.execute("DELETE FROM smells")
        conn.execute("DELETE FROM releases")
        conn.commit()
