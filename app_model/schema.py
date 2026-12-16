"""Idempotent database schema for accounts, imported collisions and private notes."""


def initialise_schema(connection) -> None:
    """Create all tables. Re-running this function never deletes existing records."""
    with connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS collisions (
                collision_id TEXT PRIMARY KEY,
                collision_date TEXT NOT NULL,
                collision_time TEXT,
                severity TEXT NOT NULL,
                vehicles INTEGER,
                casualties INTEGER,
                speed_limit INTEGER,
                weather TEXT,
                road_surface TEXT,
                light_conditions TEXT,
                latitude REAL,
                longitude REAL,
                urban_rural TEXT,
                local_authority TEXT
            );
            CREATE TABLE IF NOT EXISTS user_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                severity TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS user_collision_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                collision_id TEXT NOT NULL,
                collision_date TEXT NOT NULL,
                collision_time TEXT,
                severity TEXT NOT NULL,
                vehicles INTEGER,
                casualties INTEGER,
                speed_limit INTEGER,
                weather TEXT,
                road_surface TEXT,
                light_conditions TEXT,
                latitude REAL,
                longitude REAL,
                urban_rural TEXT,
                local_authority TEXT,
                source_note TEXT NOT NULL DEFAULT 'User-created working copy',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(user_id, collision_id)
            );
            CREATE INDEX IF NOT EXISTS idx_collision_date ON collisions(collision_date);
            CREATE INDEX IF NOT EXISTS idx_user_records_owner ON user_records(user_id);
            CREATE INDEX IF NOT EXISTS idx_user_collisions_owner ON user_collision_records(user_id);
            """
        )
