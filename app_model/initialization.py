"""One-time, safe data initialisation for local runs and Streamlit Cloud."""
from pathlib import Path
from threading import Lock
from fetch_data import download_collision_data
from load_data import import_collisions
from app_model.schema import initialise_schema
from app_model.db import DatabaseManager

INITIALISATION_LOCK = Lock()


def ensure_collision_data(manager=None, raw_path=Path("DATA") / "collisions_2025_raw.csv"):
    """Return (ready, message); import only if the official table is empty."""
    manager = manager or DatabaseManager()
    # A simple process lock prevents two Streamlit requests downloading together.
    with INITIALISATION_LOCK:
        with manager.connect() as connection:
            initialise_schema(connection)
            count = connection.execute("SELECT COUNT(*) FROM collisions").fetchone()[0]
        if count:
            return True, f"Collision data ready ({count:,} records)."
        try:
            if not raw_path.exists():
                download_collision_data(destination=raw_path)
            report = import_collisions(raw_path=raw_path, database=manager)
            return True, f"Imported {report['output_rows']:,} official collision records."
        except Exception as error:
            return False, f"Collision data initialisation failed: {error}"
