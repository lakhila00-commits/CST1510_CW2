"""Read-only access to imported public collision data."""
import pandas as pd
from pathlib import Path


def read_collisions(database_manager):
    return _read_collisions(str(database_manager.path))


def _read_collisions(path):
    """Read from a short-lived connection; Streamlit can cache the caller if required."""
    from app_model.db import DatabaseManager
    database_manager = DatabaseManager(Path(path))
    with database_manager.connect() as connection:
        return pd.read_sql_query("SELECT * FROM collisions", connection)
