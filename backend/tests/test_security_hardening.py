
import pytest

from pydantic import ValidationError

from app.core.config import Settings


def test_registration_does_not_expose_password(client):

    password = "abc123"

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "security@example.com",
            "password": password
        }
    )

    assert response.status_code == 422
    assert password not in response.text


def test_login_does_not_expose_password(client):

    password = "SensitivePassword123" * 10

    response = client.post(
        "/api/auth/login",
        json={
            "email": "security@example.com",
            "password": password
        }
    )

    assert response.status_code == 422
    assert password not in response.text


def test_validation_errors_do_not_expose_input(client):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "",
            "email": "invalid-email",
            "password": "short"
        }
    )

    assert response.status_code == 422

    for error in response.json()["detail"]:
        assert "input" not in error


@pytest.mark.parametrize("algorithm", [
    "none",
    "HS384",
    "HS512",
    "RS256"
])
def test_unsupported_jwt_algorithm_is_rejected(algorithm):

    with pytest.raises(ValidationError):
        Settings(jwt_algorithm=algorithm)


def test_database_engine_hides_parameters():

    from app.database.connection import engine

    assert engine.hide_parameters is True

def test_unknown_email_performs_password_verification(
    client, monkeypatch
):
    from app.services import auth_service

    calls = []

    original_verify = auth_service.verify_password

    def tracked_verify(password, hashed_password):
        calls.append(hashed_password)

        return original_verify(
            password,
            hashed_password
        )

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        tracked_verify
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert len(calls) == 1


def test_login_failure_responses_are_identical(client):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Security User",
            "email": "timing@example.com",
            "password": "CorrectPassword123"
        }
    )

    assert response.status_code == 201

    wrong_password = client.post(
        "/api/auth/login",
        json={
            "email": "timing@example.com",
            "password": "WrongPassword123"
        }
    )

    unknown_email = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "WrongPassword123"
        }
    )

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401

    assert wrong_password.json() == unknown_email.json()
