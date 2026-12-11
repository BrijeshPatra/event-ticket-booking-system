
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.models.event import Event
from sqlalchemy import select
import pytest
from sqlalchemy.exc import IntegrityError

def test_create_event():
    event_datetime = datetime.now(timezone.utc) + timedelta(days=7)

    event = Event(
        event_code="EVT001",
        name="Tech Conference",
        venue="Bhubaneswar",
        category="Technology",
        event_datetime=event_datetime,
        ticket_price=Decimal("499.99"),
        seats_available=100
    )

    assert event.event_code == "EVT001"
    assert event.name == "Tech Conference"
    assert event.venue == "Bhubaneswar"
    assert event.category == "Technology"
    assert event.event_datetime == event_datetime
    assert event.ticket_price == Decimal("499.99")
    assert event.seats_available == 100


def test_persist_event(db_session):
    event_datetime = datetime.now(timezone.utc) + timedelta(days=7)

    event = Event(
        event_code="EVT002",
        name="Music Festival",
        venue="Bhubaneswar",
        category="Music",
        event_datetime=event_datetime,
        ticket_price=Decimal("999.99"),
        seats_available=200
    )

    db_session.add(event)
    db_session.flush()

    assert event.id is not None
    assert event.created_at is not None
    assert event.updated_at is not None

    event_id = event.id

    db_session.expunge_all()

    saved_event = db_session.scalar(
        select(Event).where(Event.id == event_id)
    )

    assert saved_event is not None
    assert saved_event.event_code == "EVT002"
    assert saved_event.name == "Music Festival"
    assert saved_event.venue == "Bhubaneswar"
    assert saved_event.category == "Music"
    assert saved_event.event_datetime == event_datetime
    assert saved_event.ticket_price == Decimal("999.99")
    assert saved_event.seats_available == 200


def build_event(**overrides):
    data = {
        "event_code": "EVT003",
        "name": "Tech Conference",
        "venue": "Bhubaneswar",
        "category": "Technology",
        "event_datetime": datetime.now(timezone.utc)
        + timedelta(days=7),
        "ticket_price": Decimal("499.99"),
        "seats_available": 100
    }

    data.update(overrides)

    return Event(**data)


def test_duplicate_event_code_not_allowed(db_session):
    event1 = build_event()
    event2 = build_event()

    db_session.add(event1)
    db_session.flush()

    db_session.add(event2)

    with pytest.raises(IntegrityError) as exc:
        db_session.flush()

    assert exc.value.orig.sqlstate == "23505"


def test_negative_ticket_price_not_allowed(db_session):
    event = build_event(
        ticket_price=Decimal("-100.00")
    )

    db_session.add(event)

    with pytest.raises(IntegrityError) as exc:
        db_session.flush()

    assert exc.value.orig.sqlstate == "23514"
    assert (
        exc.value.orig.diag.constraint_name
        == "ck_events_ticket_price"
    )


def test_negative_seats_not_allowed(db_session):
    event = build_event(seats_available=-10)

    db_session.add(event)

    with pytest.raises(IntegrityError) as exc:
        db_session.flush()

    assert exc.value.orig.sqlstate == "23514"
    assert (
        exc.value.orig.diag.constraint_name
        == "ck_events_seats_available"
    )

