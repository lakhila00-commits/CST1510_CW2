"""Read-only access to official collision data."""
import pandas as pd


def read_collisions(database_manager):
    with database_manager.connect() as connection:
        return pd.read_sql_query("SELECT * FROM collisions", connection)
