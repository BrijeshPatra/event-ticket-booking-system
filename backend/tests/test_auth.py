
from sqlalchemy import select

from app.models.user import User
from app.core.security import verify_password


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
