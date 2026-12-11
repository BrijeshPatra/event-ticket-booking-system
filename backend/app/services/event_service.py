
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreate, EventSearchFilters

from app.schemas.event import AddSeatsRequest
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


def search_events(
    db: Session,
    filters: EventSearchFilters
) -> list[Event]:

    statement = select(Event).where(
        Event.event_datetime > datetime.now(timezone.utc)
    )

    if filters.name:
        statement = statement.where(
            Event.name.icontains(
                filters.name.strip(),
                autoescape=True
            )
        )

    if filters.venue:
        statement = statement.where(
            Event.venue.icontains(
                filters.venue.strip(),
                autoescape=True
            )
        )

    if filters.category:
        statement = statement.where(
            func.lower(Event.category)
            == filters.category.strip().lower()
        )

    if filters.start_date is not None:
        statement = statement.where(
            Event.event_datetime >= filters.start_date
        )

    if filters.end_date is not None:
        statement = statement.where(
            Event.event_datetime <= filters.end_date
        )

    if filters.min_price is not None:
        statement = statement.where(
            Event.ticket_price >= filters.min_price
        )

    if filters.max_price is not None:
        statement = statement.where(
            Event.ticket_price <= filters.max_price
        )

    statement = statement.order_by(
        Event.event_datetime.asc(),
        Event.id.asc()
    )

    return list(db.scalars(statement).all())


def update_event(
    db: Session,
    event_id: int,
    request: EventCreate
) -> Event:

    statement = (
        select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    )

    event = db.scalar(statement)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    for field, value in request.model_dump().items():
        setattr(event, field, value)

    try:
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


def get_event_for_update(
    db: Session,
    event_id: int
) -> Event:

    statement = (
        select(Event)
        .where(Event.id == event_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    event = db.scalar(statement)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return event


def delete_event(
    db: Session,
    event_id: int
) -> None:

    event = get_event_for_update(db, event_id)

    try:
        db.delete(event)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise


def add_seats(
    db: Session,
    event_id: int,
    request: AddSeatsRequest
) -> Event:

    event = get_event_for_update(db, event_id)

    updated_seats = (
        event.seats_available + request.seats
    )

    if updated_seats > 2147483647:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Seat capacity exceeds maximum allowed limit"
        )

    event.seats_available = updated_seats

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise

    db.refresh(event)

    return event
