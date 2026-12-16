"""Filter and calculate honest descriptive statistics for collisions."""
import pandas as pd


class CollisionAnalytics:
    """Analytics helpers; counts describe recorded collisions, not road-user risk."""

    @staticmethod
    def filter_data(data, start_date=None, end_date=None, severities=None, speed_limits=None,
                    weather=None, surfaces=None, lights=None, areas=None):
        result = data.copy()
        dates = pd.to_datetime(result["collision_date"])
        if start_date is not None:
            result = result[dates >= pd.Timestamp(start_date)]
            dates = pd.to_datetime(result["collision_date"])
        if end_date is not None:
            result = result[dates <= pd.Timestamp(end_date)]
        for column, values in [("severity", severities), ("speed_limit", speed_limits), ("weather", weather), ("road_surface", surfaces), ("light_conditions", lights), ("urban_rural", areas)]:
            # None means no filter; an empty list means the user selected none.
            if values is not None:
                if column == "speed_limit" and "Not recorded" in values:
                    numeric_values = [value for value in values if value != "Not recorded"]
                    result = result[result[column].isin(numeric_values) | result[column].isna()]
                else:
                    result = result[result[column].isin(values)]
        return result

    @staticmethod
    def kpis(data):
        return {
            "total_collisions": int(len(data)),
            "total_casualties": int(pd.to_numeric(data["casualties"], errors="coerce").fillna(0).sum()),
            "fatal_collisions": int((data["severity"] == "Fatal").sum()),
            "serious_collisions": int((data["severity"] == "Serious").sum()),
            "average_casualties": round(float(pd.to_numeric(data["casualties"], errors="coerce").mean()), 2)
            if not data.empty and pd.notna(pd.to_numeric(data["casualties"], errors="coerce").mean()) else 0,
        }

    @staticmethod
    def monthly_trend(data):
        dates = pd.to_datetime(data["collision_date"])
        return data.assign(month=dates.dt.to_period("M").astype(str)).groupby("month").size().reset_index(name="collisions")

    @staticmethod
    def verified_context(data):
        """Aggregate only public collision data for the optional AI prompt."""
        return {
            "kpis": CollisionAnalytics.kpis(data),
            "monthly_collisions": CollisionAnalytics.monthly_trend(data).to_dict("records"),
            "severity_distribution": data["severity"].value_counts().to_dict(),
            "weather_distribution": data["weather"].value_counts().head(8).to_dict(),
        }
