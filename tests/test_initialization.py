import pandas as pd
import pytest
from app_model.db import DatabaseManager
from app_model.initialization import ensure_collision_data
from load_data import import_collisions


def _raw_csv(path):
    pd.DataFrame({
        "collision_index": ["X1"], "date": ["01/01/2025"], "time": ["10:00"],
        "collision_severity": [3], "number_of_vehicles": [1], "number_of_casualties": [1],
        "speed_limit": [30], "weather_conditions": [1], "road_surface_conditions": [1],
        "light_conditions": [1], "latitude": [51.5], "longitude": [-0.1],
        "urban_or_rural_area": [1], "local_authority_district": ["London"],
    }).to_csv(path, index=False)


def test_import_is_repeatable_and_preserves_users(tmp_path):
    raw = tmp_path / "raw.csv"
    _raw_csv(raw)
    manager = DatabaseManager(tmp_path / "app.db")
    import_collisions(raw_path=raw, clean_path=tmp_path / "clean.csv", database=manager)
    import_collisions(raw_path=raw, clean_path=tmp_path / "clean.csv", database=manager)
    with manager.connect() as connection:
        assert connection.execute("SELECT COUNT(*) FROM collisions").fetchone()[0] == 1


def test_initialisation_skips_download_when_raw_file_exists(tmp_path):
    raw = tmp_path / "raw.csv"
    _raw_csv(raw)
    manager = DatabaseManager(tmp_path / "fresh.db")
    ok, message = ensure_collision_data(manager, raw)
    assert ok and "Imported 1" in message
    ok, message = ensure_collision_data(manager, raw)
    assert ok and "ready" in message


def test_failed_import_keeps_existing_collision_data(tmp_path):
    raw = tmp_path / "raw.csv"
    _raw_csv(raw)
    manager = DatabaseManager(tmp_path / "app.db")
    import_collisions(raw_path=raw, clean_path=tmp_path / "clean.csv", database=manager)
    broken = tmp_path / "broken.csv"
    pd.DataFrame({"collision_index": ["bad"]}).to_csv(broken, index=False)
    with pytest.raises(Exception):
        import_collisions(raw_path=broken, clean_path=tmp_path / "broken_clean.csv", database=manager)
    with manager.connect() as connection:
        assert connection.execute("SELECT COUNT(*) FROM collisions").fetchone()[0] == 1
