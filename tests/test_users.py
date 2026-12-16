from app_model.users import AuthService


def test_valid_registration_and_hashing(manager):
    service = AuthService(manager)
    ok, _ = service.register("alice", "long-password-1", "long-password-1")
    assert ok
    with manager.connect() as connection:
        stored = connection.execute("SELECT password_hash FROM users WHERE username = ?", ("alice",)).fetchone()[0]
    assert stored != "long-password-1" and stored.startswith("$2")


def test_duplicate_and_invalid_registration(manager):
    service = AuthService(manager)
    service.register("alice", "long-password-1", "long-password-1")
    assert not service.register("alice", "long-password-1", "long-password-1")[0]
    assert not service.register("x", "short", "short")[0]


def test_correct_and_incorrect_password(manager):
    service = AuthService(manager)
    service.register("alice", "long-password-1", "long-password-1")
    assert service.authenticate("alice", "long-password-1")[0]
    assert not service.authenticate("alice", "wrong-password")[0]


def test_sql_injection_username_is_not_login(manager):
    service = AuthService(manager)
    service.register("alice", "long-password-1", "long-password-1")
    assert not service.authenticate("' OR 1=1 --", "long-password-1")[0]
