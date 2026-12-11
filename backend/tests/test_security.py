
from app.core.security import hash_password, verify_password


def test_password_is_hashed():
    password = "TestPassword123!"

    hashed_password = hash_password(password)

    assert hashed_password != password


def test_verify_correct_password():
    password = "TestPassword123!"

    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_reject_incorrect_password():
    hashed_password = hash_password("TestPassword123!")

    assert verify_password("WrongPassword", hashed_password) is False


def test_same_password_produces_different_hashes():
    password = "TestPassword123!"

    assert hash_password(password) != hash_password(password)
