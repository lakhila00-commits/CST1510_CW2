"""Small domain objects used by the ingestion layer."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CollisionRecord:
    """A validated, cleaned collision row ready for SQLite storage."""

    collision_id: str
    collision_date: str
    collision_time: Optional[str]
    severity: str
    vehicles: Optional[int]
    casualties: Optional[int]
    speed_limit: Optional[int]
    weather: str
    road_surface: str
    light_conditions: str
    latitude: Optional[float]
    longitude: Optional[float]
    urban_rural: str
    local_authority: str

    def as_database_values(self):
        """Return fields in the order used by the user working-copy SQL queries."""
        return (
            self.collision_id, self.collision_date, self.collision_time, self.severity,
            self.vehicles, self.casualties, self.speed_limit, self.weather,
            self.road_surface, self.light_conditions, self.latitude, self.longitude,
            self.urban_rural, self.local_authority,
        )
