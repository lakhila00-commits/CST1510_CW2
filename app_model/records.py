"""Private user-managed road-safety notes. All ownership checks happen in SQL."""


class UserRecordService:
    ALLOWED_SEVERITIES = {"Low", "Medium", "High", "Urgent"}

    def __init__(self, database_manager):
        self.database_manager = database_manager

    def create(self, user_id, title, location, description, severity):
        if not all(str(value).strip() for value in (title, location, description)):
            raise ValueError("Title, location and description are required.")
        if severity not in self.ALLOWED_SEVERITIES:
            raise ValueError("Choose a valid record severity.")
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
        if severity not in self.ALLOWED_SEVERITIES:
            raise ValueError("Choose a valid record severity.")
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
