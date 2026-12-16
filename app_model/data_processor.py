"""Reproducible preparation of DfT STATS19 collision CSV data."""
from pathlib import Path
import pandas as pd


class DataValidationError(ValueError):
    """Raised when a downloaded source cannot support the dashboard."""


class DataLoader:
    """Read raw CSV data without modifying the original source file."""

    def __init__(self, source_path: Path | str):
        self.source_path = Path(source_path)

    def load_csv(self) -> pd.DataFrame:
        if not self.source_path.exists():
            raise FileNotFoundError(f"Source data was not found: {self.source_path}")
        try:
            data = pd.read_csv(self.source_path, low_memory=False)
            if data.empty:
                raise DataValidationError("The source CSV contains no data rows.")
            return data
        except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
            raise DataValidationError(f"The source file is not a readable CSV: {error}") from error


class DataProcessor:
    """Validate and clean the public collision dataset, recording every removal."""

    REQUIRED_COLUMNS = {
        "collision_reference", "date", "time", "accident_severity", "number_of_vehicles",
        "number_of_casualties", "speed_limit", "weather_conditions", "road_surface_conditions",
        "light_conditions", "latitude", "longitude", "urban_or_rural_area", "local_authority_district",
    }
    # DfT changed several headers in the 2024+ specification.  Normalising
    # both spellings lets the project process a verified 2025 file and older
    # classroom examples without changing the downstream database contract.
    COLUMN_ALIASES = {
        "accident_index": "collision_reference",
        "collision_index": "collision_reference",
        "collision_severity": "accident_severity",
    }
    CODE_MAPS = {
        "accident_severity": {1: "Fatal", 2: "Serious", 3: "Slight"},
        "weather_conditions": {1: "Fine no high winds", 2: "Raining no high winds", 3: "Snowing no high winds", 4: "Fine + high winds", 5: "Raining + high winds", 6: "Snowing + high winds", 7: "Fog or mist", 8: "Other", 9: "Unknown", -1: "Data missing"},
        "road_surface_conditions": {1: "Dry", 2: "Wet or damp", 3: "Snow", 4: "Frost or ice", 5: "Flood over 3cm", 6: "Oil or diesel", 7: "Mud", -1: "Data missing"},
        "light_conditions": {1: "Daylight", 4: "Darkness - lights lit", 5: "Darkness - lights unlit", 6: "Darkness - no lighting", 7: "Darkness - lighting unknown", -1: "Data missing"},
        "urban_or_rural_area": {1: "Urban", 2: "Rural", 3: "Unallocated", -1: "Data missing"},
    }

    def __init__(self):
        self.report = {}

    def clean(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if dataframe.empty:
            raise DataValidationError("The dataset contains no rows.")
        aliases_present = {
            target: [source for source, mapped in self.COLUMN_ALIASES.items()
                     if mapped == target and source in dataframe.columns]
            for target in set(self.COLUMN_ALIASES.values())
        }
        conflicts = [target for target, sources in aliases_present.items()
                     if (target in dataframe.columns and sources) or len(sources) > 1]
        if conflicts:
            raise DataValidationError("Conflicting source columns for: " + ", ".join(conflicts))
        data = dataframe.rename(columns=self.COLUMN_ALIASES).copy()
        missing = self.REQUIRED_COLUMNS - set(data.columns)
        if missing:
            raise DataValidationError("Missing required columns: " + ", ".join(sorted(missing)))
        self.report = {"input_rows": len(data)}
        identifier = data["collision_reference"]
        valid_identifier = identifier.notna() & identifier.astype(str).str.strip().ne("")
        self.report["missing_or_blank_identifiers_removed"] = int((~valid_identifier).sum())
        data = data.loc[valid_identifier].copy()
        data["collision_reference"] = data["collision_reference"].astype(str).str.strip()
        before_deduplication = len(data)
        data = data.drop_duplicates(subset=["collision_reference"], keep="first")
        self.report["duplicate_identifiers_removed"] = before_deduplication - len(data)
        self.report["duplicate_collisions_removed"] = self.report["duplicate_identifiers_removed"]
        data["collision_date"] = pd.to_datetime(data["date"], dayfirst=True, errors="coerce")
        data["collision_time"] = pd.to_datetime(data["time"].astype(str), format="%H:%M", errors="coerce").dt.strftime("%H:%M")
        numeric_columns = ["number_of_vehicles", "number_of_casualties", "speed_limit", "latitude", "longitude"]
        for column in numeric_columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")
        severity_codes = pd.to_numeric(data["accident_severity"], errors="coerce")
        valid_severity = severity_codes.isin(self.CODE_MAPS["accident_severity"])
        valid_date = data["collision_date"].notna()
        self.report["invalid_dates_removed"] = int((~valid_date).sum())
        self.report["invalid_severity_codes_removed"] = int((~valid_severity).sum())
        data = data.loc[valid_date & valid_severity].copy()
        valid_non_negative = (data[["number_of_vehicles", "number_of_casualties", "speed_limit"]].isna() |
                              data[["number_of_vehicles", "number_of_casualties", "speed_limit"]].ge(0)).all(axis=1)
        self.report["negative_numeric_values_removed"] = int((~valid_non_negative).sum())
        data = data.loc[valid_non_negative].copy()
        valid_coordinates = ((data["latitude"].isna() | data["latitude"].between(49, 61)) &
                             (data["longitude"].isna() | data["longitude"].between(-9, 3)))
        self.report["out_of_range_coordinates_removed"] = int((~valid_coordinates).sum())
        data = data.loc[valid_coordinates].copy()
        for source_column, mapping in self.CODE_MAPS.items():
            data[source_column] = pd.to_numeric(data[source_column], errors="coerce")
            data[source_column] = data[source_column].map(mapping).fillna("Not recorded")
        data["local_authority_district"] = data["local_authority_district"].fillna("Not recorded").astype(str)
        data = data.rename(columns={
            "collision_reference": "collision_id", "accident_severity": "severity",
            "number_of_vehicles": "vehicles", "number_of_casualties": "casualties",
            "weather_conditions": "weather", "road_surface_conditions": "road_surface",
            "urban_or_rural_area": "urban_rural",
        })
        result = data[["collision_id", "collision_date", "collision_time", "severity", "vehicles", "casualties", "speed_limit", "weather", "road_surface", "light_conditions", "latitude", "longitude", "urban_rural", "local_authority_district"]].copy()
        result["collision_date"] = result["collision_date"].dt.strftime("%Y-%m-%d")
        self.report["output_rows"] = len(result)
        self.report["missing_coordinates"] = int(result[["latitude", "longitude"]].isna().any(axis=1).sum())
        if result.empty:
            raise DataValidationError("No valid collision records remain after validation.")
        return result

    def export_cleaned(self, dataframe: pd.DataFrame, output_path: Path | str) -> None:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        dataframe.to_csv(output, index=False)
