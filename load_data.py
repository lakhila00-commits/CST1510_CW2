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
    processor.export_cleaned(cleaned, clean_path)
    manager = database or DatabaseManager()
    with manager.connect() as connection:
        initialise_schema(connection)
        cleaned.to_sql("collisions_staging", connection, if_exists="replace", index=False)
        connection.execute("DELETE FROM collisions")
        connection.execute(
            """INSERT INTO collisions SELECT collision_id, collision_date, collision_time, severity,
            vehicles, casualties, speed_limit, weather, road_surface, light_conditions, latitude,
            longitude, urban_rural, local_authority_district FROM collisions_staging"""
        )
        connection.execute("DROP TABLE collisions_staging")
    return processor.report


if __name__ == "__main__":
    report = import_collisions()
    print("Imported collisions:", report)
