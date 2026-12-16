"""Central SQLite connection handling."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).parent.parent / "DATA" / "road_safety.db"


class DatabaseManager:
    """Create short-lived SQLite connections with foreign keys enabled."""

    def __init__(self, path: Path | str = DEFAULT_DB_PATH):
        self.path = Path(path)

    @contextmanager
    def connect(self):
        """Yield a transaction-safe connection and always close it afterwards."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
