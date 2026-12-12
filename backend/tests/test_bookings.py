
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select, func

from app.models.booking import Booking
from app.models.event import Event


@pytest.fixture
def user_headers(client):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "booking@example.com",
            "password": "BookingPass123"
        }
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "booking@example.com",
            "password": "BookingPass123"
        }
    )

    assert response.status_code == 200

    return {
        "Authorization":
        f"Bearer {response.json()['access_token']}"
    }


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
    db_session.commit()
    db_session.refresh(event)

    return event


def test_successful_booking(
    client, user_headers, booking_event, db_session
):

    event_id = booking_event.id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data["event_id"] == event_id
    assert data["tickets"] == 2
    assert Decimal(str(data["total_price"])) == Decimal("1000.00")
    assert data["status"] == "confirmed"

    db_session.expunge_all()

    saved_event = db_session.get(Event, event_id)
    saved_booking = db_session.get(Booking, data["id"])

    assert saved_event.seats_available == 98
    assert saved_booking is not None
    assert saved_booking.tickets == 2
    assert saved_booking.status == "confirmed"
    assert saved_booking.user.email == "booking@example.com"


def test_unauthenticated_booking(
    client, booking_event
):

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        json={"tickets": 2}
    )

    assert response.status_code == 401


def test_booking_nonexistent_event(
    client, user_headers, db_session
):

    event_id = 2147483647

    assert db_session.get(Event, event_id) is None

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


@pytest.mark.parametrize("tickets", [
    0,
    -1,
    2.5,
    True,
    "2",
    None,
    2147483648
])
def test_invalid_ticket_quantity(
    client, user_headers, booking_event,
    db_session, tickets
):

    event_id = booking_event.id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=user_headers
    )

    assert response.status_code == 422

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 100

    assert db_session.scalar(
        select(func.count()).select_from(Booking)
    ) == 0


def test_insufficient_seats(
    client, user_headers, booking_event, db_session
):

    event_id = booking_event.id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 101},
        headers=user_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 100

    assert db_session.scalar(
        select(func.count()).select_from(Booking)
    ) == 0


def test_book_all_available_seats(
    client, user_headers, booking_event, db_session
):

    event_id = booking_event.id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 100},
        headers=user_headers
    )

    assert response.status_code == 201

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 0


def test_sold_out_event_cannot_be_booked(
    client, user_headers, booking_event, db_session
):

    booking_event.seats_available = 0
    db_session.commit()

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        json={"tickets": 1},
        headers=user_headers
    )

    assert response.status_code == 409


def test_past_event_cannot_be_booked(
    client, user_headers, booking_event, db_session
):

    booking_event.event_datetime = (
        datetime.now(timezone.utc) - timedelta(days=1)
    )

    db_session.commit()

    event_id = booking_event.id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 100

    assert db_session.scalar(
        select(func.count()).select_from(Booking)
    ) == 0


def test_missing_ticket_quantity(
    client, user_headers, booking_event
):

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        json={},
        headers=user_headers
    )

    assert response.status_code == 422


def test_booking_price_remains_unchanged(
    client, user_headers, booking_event, db_session
):

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    booking_id = response.json()["id"]

    booking_event.ticket_price = Decimal("800.00")
    db_session.commit()
    db_session.expunge_all()

    saved_booking = db_session.get(Booking, booking_id)

    assert saved_booking.total_price == Decimal("1000.00")
