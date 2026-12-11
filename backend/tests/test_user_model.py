
from app.models.user import User
from sqlalchemy.orm import Session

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

def test_persist_user(test_engine):
    with Session(test_engine) as session:
        user = User(
            name="Test User",
            email="persist@example.com",
            hashed_password="sample_hash"
        )

        try:
            session.add(user)
            session.flush()

            assert user.id is not None
            assert user.role == "user"
            assert user.created_at is not None

            saved_user = session.get(User, user.id)

            assert saved_user.email == "persist@example.com"

        finally:
            session.rollback()

