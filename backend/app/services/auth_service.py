
from sqlalchemy.orm import Session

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

    db.add(user)
    db.commit()
    db.refresh(user)

    return user
