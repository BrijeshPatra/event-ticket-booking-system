
import pytest
from sqlalchemy import select

from app.models.user import User
from app.core.security import verify_password
from app.services.admin_service import create_admin


def test_create_admin(db_session):
    admin = create_admin(
        db=db_session,
        name="System Admin",
        email="admin@example.com",
        password="AdminPass123"
    )

    assert admin.id is not None
    assert admin.name == "System Admin"
    assert admin.email == "admin@example.com"
    assert admin.role == "admin"

    assert admin.hashed_password != "AdminPass123"

    assert verify_password(
        "AdminPass123",
        admin.hashed_password
    )

    admin_id = admin.id
    db_session.expunge_all()

    saved_admin = db_session.get(User, admin_id)

    assert saved_admin is not None
    assert saved_admin.role == "admin"


def test_admin_email_normalization(db_session):
    admin = create_admin(
        db=db_session,
        name="System Admin",
        email="ADMIN@EXAMPLE.COM",
        password="AdminPass123"
    )

    assert admin.email == "admin@example.com"


def test_duplicate_admin_email(db_session):
    create_admin(
        db=db_session,
        name="First Admin",
        email="admin@example.com",
        password="AdminPass123"
    )

    with pytest.raises(ValueError):
        create_admin(
            db=db_session,
            name="Second Admin",
            email="admin@example.com",
            password="AnotherPass123"
        )


def test_existing_user_cannot_be_overwritten(db_session):
    user = User(
        name="Regular User",
        email="user@example.com",
        hashed_password="sample_hash",
        role="user"
    )

    db_session.add(user)
    db_session.commit()

    with pytest.raises(ValueError):
        create_admin(
            db=db_session,
            name="System Admin",
            email="user@example.com",
            password="AdminPass123"
        )

    saved_user = db_session.scalar(
        select(User).where(
            User.email == "user@example.com"
        )
    )

    assert saved_user.role == "user"
    assert saved_user.hashed_password == "sample_hash"
