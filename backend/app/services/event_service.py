
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreate
from datetime import datetime, timezone
from sqlalchemy import select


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


def list_upcoming_events(db: Session) -> list[Event]:

    statement = (
        select(Event)
        .where(
            Event.event_datetime > datetime.now(timezone.utc)
        )
        .order_by(
            Event.event_datetime.asc(),
            Event.id.asc()
        )
    )

    return list(db.scalars(statement).all())

