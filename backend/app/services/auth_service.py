
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.core.security import hash_password


def register_user(
    db: Session,
    request: RegisterRequest
) -> User:

    user = User(
        name=request.name,
        email=request.email,
        hashed_password=hash_password(request.password),
        role="user"
    )

    try:
        db.add(user)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            ) from exc

        raise

    db.refresh(user)

    return user
