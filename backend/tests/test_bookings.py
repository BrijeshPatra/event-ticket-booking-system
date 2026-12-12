
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select, func

from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.core.security import create_access_token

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


@pytest.fixture
def confirmed_booking(
    client, user_headers, booking_event
):
    response = client.post(
        f"/api/events/{booking_event.id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    return response.json()


@pytest.fixture
def another_user_headers(client):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Another User",
            "email": "another@example.com",
            "password": "AnotherPass123"
        }
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "another@example.com",
            "password": "AnotherPass123"
        }
    )

    assert response.status_code == 200

    return {
        "Authorization":
        f"Bearer {response.json()['access_token']}"
    }


def test_get_my_bookings(
    client, user_headers, confirmed_booking
):

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == confirmed_booking["id"]
    assert data[0]["tickets"] == 2
    assert data[0]["status"] == "confirmed"


def test_empty_booking_history(
    client, user_headers
):

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_booking_history_requires_authentication(client):

    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_cannot_view_other_users_bookings(
    client, confirmed_booking, another_user_headers
):

    response = client.get(
        "/api/bookings/me",
        headers=another_user_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_successful_cancellation(
    client, user_headers, confirmed_booking,
    db_session
):

    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    db_session.expunge_all()

    saved_booking = db_session.get(
        Booking, booking_id
    )

    saved_event = db_session.get(
        Event, event_id
    )

    assert saved_booking.status == "cancelled"
    assert saved_event.seats_available == 100
    assert saved_booking.tickets == 2
    assert saved_booking.total_price == Decimal("1000.00")


def test_cannot_cancel_twice(
    client, user_headers, confirmed_booking,
    db_session
):

    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]

    url = f"/api/bookings/{booking_id}/cancel"

    first = client.post(url, headers=user_headers)
    second = client.post(url, headers=user_headers)

    assert first.status_code == 200
    assert second.status_code == 409

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 100


def test_cannot_cancel_another_users_booking(
    client, confirmed_booking, another_user_headers,
    db_session
):

    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=another_user_headers
    )

    assert response.status_code == 403

    db_session.expunge_all()

    assert db_session.get(
        Booking, booking_id
    ).status == "confirmed"

    assert db_session.get(
        Event, event_id
    ).seats_available == 98


def test_cancellation_requires_authentication(
    client, confirmed_booking
):

    response = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel"
    )

    assert response.status_code == 401


def test_cancel_nonexistent_booking(
    client, user_headers, db_session
):

    booking_id = 2147483647

    assert db_session.get(
        Booking, booking_id
    ) is None

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_cannot_cancel_after_event_starts(
    client, user_headers, confirmed_booking,
    db_session
):

    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]

    event = db_session.get(Event, event_id)

    event.event_datetime = (
        datetime.now(timezone.utc)
        - timedelta(minutes=1)
    )

    db_session.commit()

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(
        Booking, booking_id
    ).status == "confirmed"

    assert db_session.get(
        Event, event_id
    ).seats_available == 98


def test_cancelled_booking_remains_in_history(
    client, user_headers, confirmed_booking
):

    booking_id = confirmed_booking["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == booking_id
    assert data[0]["status"] == "cancelled"


@pytest.mark.parametrize("booking_id", [
    0,
    -1,
    2147483648,
    "invalid"
])
def test_invalid_cancellation_booking_id(
    client, user_headers, booking_id
):

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 422


def test_booking_transaction_rollback(
    client, user_headers, booking_event,
    db_session, monkeypatch
):
    from app.services.booking_service import book_event
    from app.schemas.booking import BookingRequest
    from app.models.user import User

    event_id = booking_event.id

    user = db_session.scalar(
        select(User).where(
            User.email == "booking@example.com"
        )
    )

    user_id = user.id

    def failing_commit():
        db_session.flush()
        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(
        db_session, "commit", failing_commit
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated database failure"
    ):
        book_event(
            db_session,
            event_id,
            user_id,
            BookingRequest(tickets=2)
        )

    db_session.expunge_all()

    event = db_session.get(Event, event_id)

    booking_count = db_session.scalar(
        select(func.count())
        .select_from(Booking)
        .where(Booking.event_id == event_id)
    )

    assert event.seats_available == 100
    assert booking_count == 0


def test_cancellation_transaction_rollback(
    confirmed_booking, db_session, monkeypatch
):
    from app.services.booking_service import cancel_booking

    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]
    user_id = confirmed_booking["user_id"]

    def failing_commit():
        db_session.flush()
        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(
        db_session, "commit", failing_commit
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated database failure"
    ):
        cancel_booking(
            db_session,
            booking_id,
            user_id
        )

    db_session.expunge_all()

    booking = db_session.get(Booking, booking_id)
    event = db_session.get(Event, event_id)

    assert booking.status == "confirmed"
    assert event.seats_available == 98


@pytest.fixture
def booking_admin_headers(client, db_session):
    from app.services.admin_service import create_admin

    create_admin(
        db_session,
        name="Booking Admin",
        email="bookingadmin@example.com",
        password="AdminPass123"
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "bookingadmin@example.com",
            "password": "AdminPass123"
        }
    )

    assert response.status_code == 200

    return {
        "Authorization":
        f"Bearer {response.json()['access_token']}"
    }


def test_cannot_delete_event_with_bookings(
    client, booking_admin_headers,
    confirmed_booking, db_session
):
    event_id = confirmed_booking["event_id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=booking_admin_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(Event, event_id) is not None

    assert db_session.get(
        Booking, confirmed_booking["id"]
    ) is not None


def test_cannot_delete_event_with_cancelled_bookings(
    client, booking_admin_headers,
    user_headers, confirmed_booking, db_session
):
    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200

    response = client.delete(
        f"/api/events/{event_id}",
        headers=booking_admin_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(Event, event_id) is not None

    assert db_session.get(
        Booking, booking_id
    ).status == "cancelled"


def test_update_cannot_overwrite_reserved_inventory(
    client, booking_admin_headers,
    confirmed_booking, db_session
):
    event_id = confirmed_booking["event_id"]

    event = db_session.get(Event, event_id)

    payload = {
        "event_code": event.event_code,
        "name": "Updated Music Festival",
        "venue": event.venue,
        "category": event.category,
        "event_datetime": event.event_datetime.isoformat(),
        "ticket_price": str(event.ticket_price),
        "seats_available": 100
    }

    response = client.put(
        f"/api/events/{event_id}",
        json=payload,
        headers=booking_admin_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    saved_event = db_session.get(Event, event_id)

    assert saved_event.seats_available == 98
    assert saved_event.name == "Music Festival"


def test_add_seats_considers_reserved_tickets(
    client, booking_admin_headers,
    confirmed_booking, db_session
):
    event_id = confirmed_booking["event_id"]

    event = db_session.get(Event, event_id)

    event.seats_available = 2147483645

    db_session.commit()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 1},
        headers=booking_admin_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 2147483645


def test_cancellation_seat_overflow_protection(
    client, user_headers,
    confirmed_booking, db_session
):
    booking_id = confirmed_booking["id"]
    event_id = confirmed_booking["event_id"]

    event = db_session.get(Event, event_id)

    event.seats_available = 2147483647

    db_session.commit()

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    assert db_session.get(
        Event, event_id
    ).seats_available == 2147483647

    assert db_session.get(
        Booking, booking_id
    ).status == "confirmed"


def test_booking_history_includes_event_details(
    client,
    user_headers,
    booking_event,
    confirmed_booking
):
    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    bookings = response.json()
    assert len(bookings) == 1

    event = bookings[0]["event"]

    assert event["id"] == bookings[0]["event_id"]
    assert event["name"] == "Music Festival"
    assert event["venue"] == "Bhubaneswar"
    assert event["category"] == "Music"
    assert "event_datetime" in event


def test_booking_history_preserves_booking_details(
    client,
    user_headers,
    booking_event,
    confirmed_booking
):
    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    booking = response.json()[0]

    assert booking["tickets"] == 2
    assert booking["status"] == "confirmed"
    assert float(booking["total_price"]) == 1000.0
    assert "booked_at" in booking
