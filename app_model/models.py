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
