"""SQLite database connection and schema initialization."""
import sqlite3
import uuid
from pathlib import Path
from config import settings


def get_connection() -> sqlite3.Connection:
    """Get a new SQLite connection with row factory."""
    db_path = Path(settings.database_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    # One connection per request. FastAPI may resume dependencies on another worker.
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def get_db():
    """FastAPI dependency: yields a connection, closes after request."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def init_schema():
    """Create tables if they don't exist. Called on startup."""
    conn = get_connection()
    try:
        if conn.execute("SELECT 1 FROM sqlite_master WHERE name='tasks'").fetchone() and (not conn.execute(
                "SELECT 1 FROM sqlite_master WHERE name='actent_migrations'").fetchone() or not conn.execute(
                'SELECT 1 FROM actent_migrations WHERE version=5').fetchone()):
            from database.snapshot import snapshot
            snapshot(settings.database_path, settings.database_path + ".before-actent-" + uuid.uuid4().hex)
        conn.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS actent_migrations(version INTEGER PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS receipts(
                owner_id TEXT NOT NULL REFERENCES users(id), route TEXT NOT NULL,
                key TEXT NOT NULL, digest TEXT NOT NULL, response TEXT NOT NULL,
                PRIMARY KEY(owner_id,route,key));
            CREATE TABLE IF NOT EXISTS legacy_sources(
                owner_id TEXT NOT NULL REFERENCES users(id), workspace TEXT NOT NULL,
                original_id TEXT NOT NULL, task_id TEXT NOT NULL, original_json TEXT NOT NULL,
                PRIMARY KEY(owner_id,workspace,original_id));
            INSERT OR IGNORE INTO actent_migrations VALUES(1);
            CREATE TABLE IF NOT EXISTS users (
                id              TEXT PRIMARY KEY,
                email           TEXT UNIQUE NOT NULL,
                password_hash   TEXT NOT NULL,
                created_at      TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id              TEXT PRIMARY KEY,
                user_id         TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title           TEXT NOT NULL,
                description     TEXT DEFAULT '',
                category        TEXT DEFAULT 'other',
                importance      INTEGER DEFAULT 5,
                urgency         INTEGER DEFAULT 8,
                deadline        TEXT,
                created_at      TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at      TEXT NOT NULL DEFAULT (datetime('now')),
                completed       INTEGER DEFAULT 0,
                completed_at    TEXT,
                notes           TEXT DEFAULT '',
                reminder_at     TEXT,
                polish_data     TEXT
            );

            CREATE TABLE IF NOT EXISTS subtasks (
                id          TEXT PRIMARY KEY,
                task_id     TEXT NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
                text        TEXT NOT NULL,
                done        INTEGER DEFAULT 0,
                sort_order  INTEGER DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id);
            CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(completed);
            CREATE INDEX IF NOT EXISTS idx_subtasks_task_id ON subtasks(task_id);
        """)
        install_planning(conn)
        conn.commit()
    finally:
        conn.close()


def install_planning(conn):
    # Called in the same startup transaction as the bridge schema.
    statements = [
        """CREATE TABLE IF NOT EXISTS focus_sessions(
          id TEXT PRIMARY KEY, owner_id TEXT NOT NULL REFERENCES users(id), task_id TEXT REFERENCES tasks(id) ON DELETE SET NULL,
          status TEXT NOT NULL, started_at TEXT NOT NULL, paused_at TEXT, ended_at TEXT,
          paused_seconds REAL NOT NULL DEFAULT 0, note TEXT NOT NULL DEFAULT '')""",
        "CREATE UNIQUE INDEX IF NOT EXISTS single_focus ON focus_sessions(owner_id) WHERE ended_at IS NULL",
        "INSERT OR IGNORE INTO actent_migrations VALUES(3)",
        """CREATE TABLE IF NOT EXISTS intentions(
          id TEXT PRIMARY KEY, owner_id TEXT NOT NULL REFERENCES users(id), title TEXT NOT NULL,
          why TEXT NOT NULL, success_criteria TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1,
          created_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS proposals(
          id TEXT PRIMARY KEY, owner_id TEXT NOT NULL REFERENCES users(id), payload TEXT NOT NULL,
          payload_hash TEXT NOT NULL, base_versions TEXT NOT NULL, expires_at TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'draft', accepted TEXT)""",
        """CREATE TABLE IF NOT EXISTS action_details(
          task_id TEXT PRIMARY KEY REFERENCES tasks(id) ON DELETE CASCADE,
          owner_id TEXT NOT NULL REFERENCES users(id), intention_id TEXT REFERENCES intentions(id) ON DELETE SET NULL,
          estimated_minutes INTEGER, remaining_minutes INTEGER, long_term_value REAL,
          next_action TEXT NOT NULL DEFAULT '', acceptance_criteria TEXT NOT NULL DEFAULT '',
          cue TEXT, response TEXT, obstacle TEXT, coping_plan TEXT, alternative TEXT,
          version INTEGER NOT NULL DEFAULT 1)""",
        """CREATE TABLE IF NOT EXISTS dependencies(
          owner_id TEXT NOT NULL REFERENCES users(id), task_id TEXT NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
          prerequisite_id TEXT NOT NULL REFERENCES tasks(id), PRIMARY KEY(task_id,prerequisite_id),
          CHECK(task_id != prerequisite_id))""",
        "CREATE INDEX IF NOT EXISTS by_prerequisite ON dependencies(owner_id,prerequisite_id)",
        "CREATE INDEX IF NOT EXISTS by_goal ON action_details(owner_id,intention_id)",
        """CREATE TRIGGER IF NOT EXISTS task_revision AFTER UPDATE ON tasks BEGIN
           UPDATE action_details SET version=version+1 WHERE task_id=NEW.id; END""",
        "INSERT OR IGNORE INTO actent_migrations VALUES(2)",
    ]
    for statement in statements:
        conn.execute(statement)

    columns = {r["name"] for r in conn.execute("PRAGMA table_info(action_details)")}
    for name,kind in (("manual_urgency","INTEGER"),("computed_urgency","INTEGER"),("urgency_mode","TEXT")):
        if name not in columns:
            conn.execute(f"ALTER TABLE action_details ADD COLUMN {name} {kind}")
    conn.execute("INSERT OR IGNORE INTO actent_migrations VALUES(4)")

    if not conn.execute("SELECT 1 FROM actent_migrations WHERE version=5").fetchone():
        conn.execute("""INSERT OR IGNORE INTO action_details(task_id,owner_id)
                        SELECT id,user_id FROM tasks""")
        conn.execute("""UPDATE action_details SET
                        manual_urgency=COALESCE(manual_urgency,(SELECT urgency FROM tasks WHERE id=task_id)),
                        urgency_mode=COALESCE(urgency_mode,CASE WHEN
                        (SELECT deadline FROM tasks WHERE id=task_id) IS NULL THEN 'manual' ELSE 'auto' END)
                        WHERE manual_urgency IS NULL OR urgency_mode IS NULL""")
        conn.execute("INSERT INTO actent_migrations VALUES(5)")
