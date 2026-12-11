
from app.core.security import hash_password, verify_password
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import settings
from app.core.security import create_access_token, decode_access_token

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


def test_decode_valid_access_token():
    token = create_access_token(user_id=1)

    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert "iat" in payload
    assert "exp" in payload
    assert payload["exp"] > payload["iat"]


def test_reject_invalid_access_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")


def test_reject_expired_access_token():
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "iat": now - timedelta(minutes=60),
        "exp": now - timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_reject_token_with_invalid_signature():
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "iat": now,
        "exp": now + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        "different-secret-key-for-testing-only",
        algorithm=settings.jwt_algorithm
    )

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(token)


def test_reject_token_without_subject():
    now = datetime.now(timezone.utc)

    payload = {
        "iat": now,
        "exp": now + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    with pytest.raises(jwt.MissingRequiredClaimError):
        decode_access_token(token)
