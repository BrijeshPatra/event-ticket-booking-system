
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.core.security import hash_password


def create_admin(
    db: Session,
    name: str,
    email: str,
    password: str
) -> User:

    request = RegisterRequest(
        name=name,
        email=email,
        password=password
    )

    admin = User(
        name=request.name,
        email=request.email,
        hashed_password=hash_password(request.password),
        role="admin"
    )

    try:
        db.add(admin)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise ValueError(
                "Email already registered"
            ) from exc

        raise

    db.refresh(admin)

    return admin
