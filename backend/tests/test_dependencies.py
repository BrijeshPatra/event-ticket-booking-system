
import pytest

from fastapi import HTTPException

from app.models.user import User
from app.core.dependencies import require_admin


def test_admin_access_allowed():
    user = User(
        name="Admin User",
        email="admin@example.com",
        hashed_password="sample_hash",
        role="admin"
    )

    result = require_admin(user)

    assert result == user


def test_regular_user_admin_access_denied():
    user = User(
        name="Regular User",
        email="user@example.com",
        hashed_password="sample_hash",
        role="user"
    )

    with pytest.raises(HTTPException) as exc_info:
        require_admin(user)

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Admin access required"
