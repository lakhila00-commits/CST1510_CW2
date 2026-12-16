"""Clean raw DfT data, retain a separate cleaned CSV, then bulk-load SQLite."""
from pathlib import Path
from app_model.data_processor import DataLoader, DataProcessor
from app_model.db import DatabaseManager
from app_model.schema import initialise_schema

RAW_PATH = Path("DATA") / "collisions_2025_raw.csv"
CLEAN_PATH = Path("DATA") / "collisions_2025_clean.csv"


def import_collisions(raw_path=RAW_PATH, clean_path=CLEAN_PATH, database=None):
    loader = DataLoader(raw_path)
    processor = DataProcessor()
    cleaned = processor.clean(loader.load_csv())
    manager = database or DatabaseManager()
    with manager.connect() as connection:
        initialise_schema(connection)
        # A staging table and one transaction ensure a failed import leaves the
        # existing official collision table untouched.
        cleaned.to_sql("collisions_staging", connection, if_exists="replace", index=False)
        connection.execute(
            """INSERT INTO collisions SELECT collision_id, collision_date, collision_time, severity,
            vehicles, casualties, speed_limit, weather, road_surface, light_conditions, latitude,
            longitude, urban_rural, local_authority_district FROM collisions_staging WHERE 1=1
            ON CONFLICT(collision_id) DO UPDATE SET
                collision_date=excluded.collision_date, collision_time=excluded.collision_time,
                severity=excluded.severity, vehicles=excluded.vehicles, casualties=excluded.casualties,
                speed_limit=excluded.speed_limit, weather=excluded.weather, road_surface=excluded.road_surface,
                light_conditions=excluded.light_conditions, latitude=excluded.latitude, longitude=excluded.longitude,
                urban_rural=excluded.urban_rural, local_authority=excluded.local_authority"""
        )
        connection.execute("DROP TABLE collisions_staging")
    processor.export_cleaned(cleaned, clean_path)
    return processor.report


if __name__ == "__main__":
    report = import_collisions()
    print("Imported collisions:", report)
