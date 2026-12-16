from app_model.users import AuthService
from app_model.records import UserRecordService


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
