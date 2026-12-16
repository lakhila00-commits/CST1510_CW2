from app_model.users import AuthService
from app_model.records import UserRecordService
from app_model.records import UserCollisionService
from app_model.models import CollisionRecord


def _user(service, name):
    service.register(name, "long-password-1", "long-password-1")
    return service.authenticate(name, "long-password-1")[2]["id"]


def test_record_crud(manager):
    users, records = AuthService(manager), UserRecordService(manager)
    owner = _user(users, "owner")
    record_id = records.create(owner, "Junction", "A1", "Observe lighting", "High")
    assert len(records.list_for_user(owner)) == 1
    assert records.update(record_id, owner, "Junction revised", "A1", "Updated", "Medium")
    assert records.delete(record_id, owner)
    assert records.list_for_user(owner) == []


def test_other_user_cannot_change_private_record(manager):
    users, records = AuthService(manager), UserRecordService(manager)
    owner, other = _user(users, "owner"), _user(users, "other")
    record_id = records.create(owner, "Junction", "A1", "Observe", "High")
    assert not records.update(record_id, other, "Bad", "A1", "Bad", "Low")
    assert not records.delete(record_id, other)


def test_invalid_note_update_is_rejected(manager):
    users, records = AuthService(manager), UserRecordService(manager)
    owner = _user(users, "owner")
    record_id = records.create(owner, "Title", "Road", "Text", "Low")
    import pytest
    with pytest.raises(ValueError):
        records.update(record_id, owner, "", "Road", "Text", "Low")


def test_user_collision_working_copy_crud_and_ownership(manager):
    users, service = AuthService(manager), UserCollisionService(manager)
    owner, other = _user(users, "owner"), _user(users, "other")
    record = CollisionRecord("WORK-1", "2025-01-01", None, "Slight", 1, 1, 30, "Fine", "Dry", "Daylight", 51.5, -0.1, "Urban", "London")
    row_id = service.create(owner, record)
    assert len(service.list_for_user(owner)) == 1
    assert service.update(row_id, owner, record)
    assert not service.update(row_id, other, record)
    assert not service.delete(row_id, other)
    assert service.delete(row_id, owner)


def test_collision_working_copy_requires_a_valid_date(manager):
    import pytest
    users, service = AuthService(manager), UserCollisionService(manager)
    owner = _user(users, "owner")
    bad_date = CollisionRecord("WORK-2", "not-a-date", None, "Slight", 1, 1, 30, "Fine", "Dry", "Daylight", 51.5, -0.1, "Urban", "London")
    with pytest.raises(ValueError, match="Collision date"):
        service.create(owner, bad_date)


def test_collision_update_handles_legacy_sqlite_bytes(manager):
    users, service = AuthService(manager), UserCollisionService(manager)
    owner = _user(users, "owner")
    record = CollisionRecord("WORK-3", "2025-01-01", None, "Slight", 1, 1, 30, "Fine", "Dry", "Daylight", 51.5, -0.1, "Urban", "London")
    row_id = service.create(owner, record)
    legacy = CollisionRecord("WORK-3", "2025-01-02", None, "Serious", b"\x02\x00\x00\x00\x00\x00\x00\x00", b"\x01\x00\x00\x00\x00\x00\x00\x00", b"\x1e\x00\x00\x00\x00\x00\x00\x00", "Fine", "Dry", "Daylight", 51.5, -0.1, "Urban", "London")
    assert service.update(row_id, owner, legacy)
