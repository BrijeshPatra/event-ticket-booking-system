
from app.models.user import User


def test_create_user():
    user = User(
        name="Test User",
        email="test@example.com",
        hashed_password="sample_hash",
        role="user"
    )

    assert user.name == "Test User"
    assert user.email == "test@example.com"
    assert user.hashed_password == "sample_hash"
    assert user.role == "user"
