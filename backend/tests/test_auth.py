
from sqlalchemy import select

from app.models.user import User
from app.core.security import verify_password
import pytest
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings
from app.core.security import create_access_token

def test_register_user(client, db_session):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "register@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["name"] == "Test User"
    assert data["email"] == "register@example.com"
    assert data["role"] == "user"
    assert "password" not in data
    assert "hashed_password" not in data

    user = db_session.scalar(
        select(User).where(
            User.email == "register@example.com"
        )
    )

    assert user is not None
    assert user.hashed_password != "TestPassword123!"
    assert verify_password(
        "TestPassword123!",
        user.hashed_password
    )


def test_register_duplicate_email(client):
    payload = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "TestPassword123!"
    }

    first_response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Email already registered"


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"email": "invalid-email"},
        {"password": "123"},
        {"name": ""},
        {"name": "   "},
        {"email": ""},
        {"password": ""}
    ]
)
def test_register_invalid_input(client, invalid_fields):
    payload = {
        "name": "Test User",
        "email": "validation@example.com",
        "password": "TestPassword123!"
    }

    payload.update(invalid_fields)

    response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "missing_field",
    ["name", "email", "password"]
)
def test_register_missing_field(client, missing_field):
    payload = {
        "name": "Test User",
        "email": "validation@example.com",
        "password": "TestPassword123!"
    }

    del payload[missing_field]

    response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert response.status_code == 422


def test_register_cannot_assign_admin_role(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "admin@example.com",
            "password": "TestPassword123!",
            "role": "admin"
        }
    )

    assert response.status_code == 422


def test_register_email_case_insensitive(client):
    payload = {
        "name": "Test User",
        "email": "TestUser@example.com",
        "password": "TestPassword123!"
    }

    first_response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert first_response.status_code == 201
    assert first_response.json()["email"] == "testuser@example.com"

    payload["email"] = "TESTUSER@example.com"

    second_response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert second_response.status_code == 409


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"name": "A" * 101},
        {"password": "A" * 129},
        {"password": "A" * 7}
    ]
)
def test_register_field_boundaries(client, invalid_fields):
    payload = {
        "name": "Test User",
        "email": "boundary@example.com",
        "password": "TestPassword123!"
    }

    payload.update(invalid_fields)

    response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert response.status_code == 422


def test_login_success(client):
    registration_response = client.post(
        "/api/auth/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "TestPassword123!"
        }
    )

    assert registration_response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "login@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["access_token"]
    assert data["token_type"] == "bearer"


def test_login_incorrect_password(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "wrongpassword@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "wrongpassword@example.com",
            "password": "IncorrectPassword"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unregistered_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_case_insensitive_email(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "caseuser@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "CASEUSER@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["access_token"]


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "invalid-email", "password": "TestPassword123!"},
        {"email": "test@example.com", "password": ""},
        {"email": "test@example.com"},
        {"password": "TestPassword123!"}
    ]
)
def test_login_invalid_input(client, payload):
    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 422


def test_get_current_user(client):
    registration_response = client.post(
        "/api/auth/register",
        json={
            "name": "Authenticated User",
            "email": "authenticated@example.com",
            "password": "TestPassword123!"
        }
    )

    assert registration_response.status_code == 201

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "authenticated@example.com",
            "password": "TestPassword123!"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == registration_response.json()["id"]
    assert data["name"] == "Authenticated User"
    assert data["email"] == "authenticated@example.com"
    assert data["role"] == "user"
    assert "password" not in data
    assert "hashed_password" not in data


def test_get_current_user_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_get_current_user_with_invalid_token(client):
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_get_current_user_with_expired_token(client):
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "1",
            "iat": now - timedelta(minutes=60),
            "exp": now - timedelta(minutes=30)
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_get_current_user_nonexistent_user(client, db_session):
    user_id = 2147483647

    assert db_session.get(User, user_id) is None

    token = create_access_token(user_id=user_id)

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "subject",
    ["invalid-id", "0", "-1", "2147483648"]
)
def test_get_current_user_invalid_subject(client, subject):
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": subject,
            "iat": now,
            "exp": now + timedelta(minutes=30)
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_get_current_user_wrong_auth_scheme(client):
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Basic invalid-credentials"
        }
    )

    assert response.status_code == 401

