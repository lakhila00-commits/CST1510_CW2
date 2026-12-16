import pytest
from app_model.db import DatabaseManager
from app_model.schema import initialise_schema


@pytest.fixture
def manager(tmp_path):
    manager = DatabaseManager(tmp_path / "test.db")
    with manager.connect() as connection:
        initialise_schema(connection)
    return manager
