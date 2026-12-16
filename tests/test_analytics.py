import pandas as pd
from app_model.analytics import CollisionAnalytics


def test_kpis_and_filters():
    frame = pd.DataFrame({"collision_date":["2025-01-01", "2025-02-01"], "severity":["Fatal", "Serious"], "casualties":[2, 1], "speed_limit":[30, 60], "weather":["Fine", "Rain"], "road_surface":["Dry", "Wet"], "light_conditions":["Daylight", "Dark"], "urban_rural":["Urban", "Rural"]})
    assert CollisionAnalytics.kpis(frame)["fatal_collisions"] == 1
    filtered = CollisionAnalytics.filter_data(frame, "2025-01-01", "2025-01-31", ["Fatal"])
    assert len(filtered) == 1


def test_empty_selection_returns_no_rows_and_empty_kpis_are_safe():
    frame = pd.DataFrame({"collision_date":["2025-01-01"], "severity":["Fatal"], "casualties":[2], "speed_limit":[None], "weather":["Fine"], "road_surface":["Dry"], "light_conditions":["Daylight"], "urban_rural":["Urban"]})
    assert CollisionAnalytics.filter_data(frame, severities=[]).empty
    assert len(CollisionAnalytics.filter_data(frame, speed_limits=["Not recorded"])) == 1
    assert CollisionAnalytics.kpis(frame.iloc[0:0])["average_casualties"] == 0
