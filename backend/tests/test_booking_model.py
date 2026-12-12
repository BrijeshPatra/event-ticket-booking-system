
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


@pytest.fixture
def booking_user(db_session):

    user = User(
        name="Booking User",
        email="booking@example.com",
        hashed_password="test_hash",
        role="user"
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def booking_event(db_session):

    event = Event(
        event_code="BOOK001",
        name="Music Festival",
        venue="Bhubaneswar",
        category="Music",
        event_datetime=datetime.now(timezone.utc)
        + timedelta(days=7),
        ticket_price=Decimal("500.00"),
        seats_available=100
    )

    db_session.add(event)
    db_session.flush()

    return event


@pytest.fixture
def booking_data(booking_user, booking_event):

    return {
        "user_id": booking_user.id,
        "event_id": booking_event.id,
        "tickets": 2,
        "total_price": Decimal("1000.00")
    }


def test_create_booking_model():

    booking = Booking(
        user_id=1,
        event_id=1,
        tickets=2,
        total_price=Decimal("1000.00"),
        status="confirmed"
    )

    assert booking.user_id == 1
    assert booking.event_id == 1
    assert booking.tickets == 2
    assert booking.total_price == Decimal("1000.00")
    assert booking.status == "confirmed"


def test_persist_booking(db_session, booking_data):

    booking = Booking(**booking_data)

    db_session.add(booking)
    db_session.flush()

    booking_id = booking.id

    assert booking_id is not None

    db_session.expunge_all()

    saved = db_session.get(Booking, booking_id)

    assert saved is not None
    assert saved.user_id == booking_data["user_id"]
    assert saved.event_id == booking_data["event_id"]
    assert saved.tickets == 2
    assert saved.total_price == Decimal("1000.00")
    assert saved.status == "confirmed"
    assert saved.booked_at is not None


@pytest.mark.parametrize("tickets", [0, -1])
def test_invalid_booking_quantity(
    db_session, booking_data, tickets
):

    booking_data["tickets"] = tickets

    db_session.add(Booking(**booking_data))

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_negative_booking_price(
    db_session, booking_data
):

    booking_data["total_price"] = Decimal("-100.00")

    db_session.add(Booking(**booking_data))

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_invalid_booking_status(
    db_session, booking_data
):

    booking_data["status"] = "invalid"

    db_session.add(Booking(**booking_data))

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_invalid_user_foreign_key(
    db_session, booking_data
):

    booking_data["user_id"] = 2147483647

    assert db_session.get(
        User, booking_data["user_id"]
    ) is None

    db_session.add(Booking(**booking_data))

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_invalid_event_foreign_key(
    db_session, booking_data
):

    booking_data["event_id"] = 2147483647

    assert db_session.get(
        Event, booking_data["event_id"]
    ) is None

    db_session.add(Booking(**booking_data))

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_event_with_booking_cannot_be_deleted(
    db_session, booking_data, booking_event
):

    booking = Booking(**booking_data)

    db_session.add(booking)
    db_session.flush()

    db_session.delete(booking_event)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_booking_relationships(
    db_session, booking_data
):

    booking = Booking(**booking_data)

    db_session.add(booking)
    db_session.flush()

    booking_id = booking.id

    db_session.expunge_all()

    saved = db_session.get(Booking, booking_id)

    assert saved.user.email == "booking@example.com"
    assert saved.event.event_code == "BOOK001"
