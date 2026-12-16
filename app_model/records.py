"""Private notes and user-owned editable copies of public collision records."""
from datetime import date
from dataclasses import replace
from app_model.models import CollisionRecord


class UserRecordService:
    ALLOWED_SEVERITIES = {"Low", "Medium", "High", "Urgent"}

    def __init__(self, database_manager):
        self.database_manager = database_manager

    def create(self, user_id, title, location, description, severity):
        self._validate(title, location, description, severity)
        with self.database_manager.connect() as connection:
            cursor = connection.execute(
                "INSERT INTO user_records (user_id, title, location, description, severity) VALUES (?, ?, ?, ?, ?)",
                (user_id, title.strip(), location.strip(), description.strip(), severity),
            )
            return cursor.lastrowid

    def list_for_user(self, user_id):
        with self.database_manager.connect() as connection:
            return connection.execute(
                "SELECT * FROM user_records WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)
            ).fetchall()

    def update(self, record_id, user_id, title, location, description, severity):
        self._validate(title, location, description, severity)
        with self.database_manager.connect() as connection:
            cursor = connection.execute(
                """UPDATE user_records SET title = ?, location = ?, description = ?, severity = ?,
                   updated_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?""",
                (title.strip(), location.strip(), description.strip(), severity, record_id, user_id),
            )
            return cursor.rowcount == 1

    def delete(self, record_id, user_id):
        with self.database_manager.connect() as connection:
            cursor = connection.execute("DELETE FROM user_records WHERE id = ? AND user_id = ?", (record_id, user_id))
            return cursor.rowcount == 1

    def _validate(self, title, location, description, severity):
        values = (title, location, description)
        if not all(isinstance(value, str) and value.strip() for value in values):
            raise ValueError("Title, location and description are required.")
        if len(title.strip()) > 100 or len(location.strip()) > 120 or len(description.strip()) > 2000:
            raise ValueError("Record text exceeds the permitted length.")
        if severity not in self.ALLOWED_SEVERITIES:
            raise ValueError("Choose a valid record severity.")


class UserCollisionService:
    """CRUD for a user-owned working copy; the official `collisions` table is read-only."""

    ALLOWED_SEVERITIES = {"Fatal", "Serious", "Slight"}

    def __init__(self, database_manager):
        self.database_manager = database_manager

    def _validate(self, record: CollisionRecord):
        if not record.collision_id.strip() or len(record.collision_id.strip()) > 30:
            raise ValueError("Collision ID is required and must be at most 30 characters.")
        try:
            date.fromisoformat(record.collision_date)
        except (TypeError, ValueError) as error:
            raise ValueError("Collision date must use YYYY-MM-DD.") from error
        if record.severity not in self.ALLOWED_SEVERITIES:
            raise ValueError("Choose Fatal, Serious or Slight severity.")
        for value, name in ((record.vehicles, "Vehicles"), (record.casualties, "Casualties"), (record.speed_limit, "Speed limit")):
            if value is not None and value < 0:
                raise ValueError(f"{name} cannot be negative.")
        if record.latitude is not None and not 49 <= record.latitude <= 61:
            raise ValueError("Latitude must be within the Great Britain range.")
        if record.longitude is not None and not -9 <= record.longitude <= 3:
            raise ValueError("Longitude must be within the Great Britain range.")

    @staticmethod
    def _integer(value):
        """Convert SQLite bytes and pandas numbers into ordinary Python integers."""
        if value is None:
            return None
        if isinstance(value, bytes):
            return int.from_bytes(value, byteorder="little", signed=True)
        return int(value)

    @staticmethod
    def _decimal(value):
        if value is None:
            return None
        if isinstance(value, bytes):
            raise ValueError("Coordinates must be valid numbers.")
        return float(value)

    def _normalise_record(self, record):
        """Keep working-copy values compatible with SQLite and validation."""
        return replace(
            record,
            vehicles=self._integer(record.vehicles),
            casualties=self._integer(record.casualties),
            speed_limit=self._integer(record.speed_limit),
            latitude=self._decimal(record.latitude),
            longitude=self._decimal(record.longitude),
        )

    def create(self, user_id, record: CollisionRecord):
        record = self._normalise_record(record)
        self._validate(record)
        with self.database_manager.connect() as connection:
            cursor = connection.execute(
                """INSERT INTO user_collision_records (user_id, collision_id, collision_date, collision_time, severity, vehicles, casualties, speed_limit, weather, road_surface, light_conditions, latitude, longitude, urban_rural, local_authority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (user_id, *record.as_database_values()),
            )
            return cursor.lastrowid

    def list_for_user(self, user_id):
        with self.database_manager.connect() as connection:
            return connection.execute("SELECT * FROM user_collision_records WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)).fetchall()

    def update(self, row_id, user_id, record: CollisionRecord):
        record = self._normalise_record(record)
        self._validate(record)
        with self.database_manager.connect() as connection:
            cursor = connection.execute(
                """UPDATE user_collision_records SET collision_id=?, collision_date=?, collision_time=?, severity=?, vehicles=?, casualties=?, speed_limit=?, weather=?, road_surface=?, light_conditions=?, latitude=?, longitude=?, urban_rural=?, local_authority=?, updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=?""",
                (*record.as_database_values(), row_id, user_id),
            )
            return cursor.rowcount == 1

    def delete(self, row_id, user_id):
        with self.database_manager.connect() as connection:
            return connection.execute("DELETE FROM user_collision_records WHERE id = ? AND user_id = ?", (row_id, user_id)).rowcount == 1
