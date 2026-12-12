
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
