
import pytest

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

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


def test_duplicate_email_not_allowed(test_engine):
    with Session(test_engine) as session:
        user1 = User(
            name="First User",
            email="duplicate@example.com",
            hashed_password="hash1"
        )

        user2 = User(
            name="Second User",
            email="duplicate@example.com",
            hashed_password="hash2"
        )

        try:
            session.add(user1)
            session.flush()

            session.add(user2)

            with pytest.raises(IntegrityError):
                session.flush()

        finally:
            session.rollback()
