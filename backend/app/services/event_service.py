
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreate


def create_event(
    db: Session,
    request: EventCreate
) -> Event:

    event = Event(**request.model_dump())

    try:
        db.add(event)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            and getattr(
                exc.orig.diag, "constraint_name", None
            ) == "events_event_code_key"
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Event code already exists"
            ) from exc

        raise

    db.refresh(event)

    return event
