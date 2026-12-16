import pandas as pd
import pytest
from app_model.data_processor import DataProcessor, DataValidationError


def valid_frame():
    return pd.DataFrame({
        "collision_reference": ["A1", "A1", "A2"], "date": ["01/01/2025", "01/01/2025", "02/01/2025"],
        "time": ["10:00", "10:00", "bad"], "accident_severity": [3, 3, 1],
        "number_of_vehicles": [2, 2, "x"], "number_of_casualties": [1, 1, 3], "speed_limit": [30, 30, 60],
        "weather_conditions": [1, 1, 7], "road_surface_conditions": [1, 1, 2], "light_conditions": [1, 1, 4],
        "latitude": [51.5, 51.5, "bad"], "longitude": [-0.1, -0.1, -1.2], "urban_or_rural_area": [1, 1, 2],
        "local_authority_district": ["London", "London", None],
    })


def test_cleaning_maps_codes_and_removes_duplicates():
    processor = DataProcessor()
    clean = processor.clean(valid_frame())
    assert len(clean) == 2
    assert processor.report["duplicate_collisions_removed"] == 1
    assert clean.iloc[0].severity == "Slight"
    assert clean.iloc[0].weather == "Fine no high winds"
    assert pd.isna(clean.iloc[1].vehicles)


def test_missing_required_column_is_rejected():
    with pytest.raises(DataValidationError, match="Missing required columns"):
        DataProcessor().clean(valid_frame().drop(columns="speed_limit"))
