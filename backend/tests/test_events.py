
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.models.event import Event
from app.services.admin_service import create_admin


@pytest.fixture
def admin_headers(client, db_session):
    create_admin(
        db=db_session,
        name="Test Admin",
        email="admin@example.com",
        password="AdminPass123"
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.com",
            "password": "AdminPass123"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_headers(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "user@example.com",
            "password": "UserPass123"
        }
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "UserPass123"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def event_payload():
    return {
        "event_code": "EVT001",
        "name": "Tech Conference",
        "venue": "Bhubaneswar",
        "category": "Technology",
        "event_datetime": (
            datetime.now(timezone.utc)
            + timedelta(days=7)
        ).isoformat(),
        "ticket_price": "499.99",
        "seats_available": 100
    }


def test_admin_can_create_event(
    client, admin_headers, event_payload, db_session
):
    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["event_code"] == "EVT001"
    assert data["name"] == "Tech Conference"
    assert data["venue"] == "Bhubaneswar"
    assert data["category"] == "Technology"
    assert Decimal(str(data["ticket_price"])) == Decimal("499.99")
    assert data["seats_available"] == 100

    db_session.expunge_all()

    saved_event = db_session.get(Event, data["id"])

    assert saved_event is not None
    assert saved_event.event_code == "EVT001"
    assert saved_event.seats_available == 100


def test_regular_user_cannot_create_event(
    client, user_headers, event_payload
):
    response = client.post(
        "/api/events",
        json=event_payload,
        headers=user_headers
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_event(
    client, event_payload
):
    response = client.post(
        "/api/events",
        json=event_payload
    )

    assert response.status_code == 401


def test_duplicate_event_code_rejected(
    client, admin_headers, event_payload, db_session
):
    first_response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers
    )

    assert second_response.status_code == 409

    events = db_session.scalars(
        select(Event).where(
            Event.event_code == "EVT001"
        )
    ).all()

    assert len(events) == 1


def test_invalid_event_data_rejected(
    client, admin_headers, event_payload
):
    event_payload["seats_available"] = -10

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 422


def test_list_upcoming_events(
    client, user_headers, event_payload, db_session
):
    future_event = Event(
        **{
            **event_payload,
            "event_code": "FUTURE001",
            "event_datetime": datetime.now(timezone.utc)
            + timedelta(days=7)
        }
    )

    past_event = Event(
        **{
            **event_payload,
            "event_code": "PAST001",
            "event_datetime": datetime.now(timezone.utc)
            - timedelta(days=7)
        }
    )

    db_session.add_all([future_event, past_event])
    db_session.commit()

    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["event_code"] == "FUTURE001"


def test_list_events_when_empty(client, user_headers):
    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_unauthenticated_user_cannot_list_events(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def test_upcoming_events_sorted_by_date(
    client, user_headers, event_payload, db_session
):
    now = datetime.now(timezone.utc)

    later_event = Event(
        **{
            **event_payload,
            "event_code": "LATER001",
            "event_datetime": now + timedelta(days=10)
        }
    )

    earlier_event = Event(
        **{
            **event_payload,
            "event_code": "EARLY001",
            "event_datetime": now + timedelta(days=2)
        }
    )

    db_session.add_all([later_event, earlier_event])
    db_session.commit()

    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["event_code"] == "EARLY001"
    assert data[1]["event_code"] == "LATER001"


def test_sold_out_event_is_listed(
    client, user_headers, event_payload, db_session
):
    event = Event(
        **{
            **event_payload,
            "event_datetime": datetime.now(timezone.utc)
            + timedelta(days=7),
            "seats_available": 0
        }
    )

    db_session.add(event)
    db_session.commit()

    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["seats_available"] == 0


@pytest.fixture
def search_events(db_session):
    now = datetime.now(timezone.utc)

    events = [
        Event(
            event_code="TECH001",
            name="Tech Conference",
            venue="Bhubaneswar",
            category="Technology",
            event_datetime=now + timedelta(days=5),
            ticket_price=Decimal("499.99"),
            seats_available=100
        ),
        Event(
            event_code="MUSIC001",
            name="Music Festival",
            venue="Mumbai",
            category="Music",
            event_datetime=now + timedelta(days=10),
            ticket_price=Decimal("999.99"),
            seats_available=200
        ),
        Event(
            event_code="TECH002",
            name="Python Workshop",
            venue="Bhubaneswar",
            category="Technology",
            event_datetime=now + timedelta(days=15),
            ticket_price=Decimal("199.99"),
            seats_available=50
        ),
        Event(
            event_code="PAST001",
            name="Old Tech Conference",
            venue="Bhubaneswar",
            category="Technology",
            event_datetime=now - timedelta(days=5),
            ticket_price=Decimal("299.99"),
            seats_available=100
        )
    ]

    db_session.add_all(events)
    db_session.commit()


@pytest.mark.parametrize(
    "params, expected_codes",
    [
        (
            {"name": "tech"},
            {"TECH001"}
        ),
        (
            {"venue": "bhubaneswar"},
            {"TECH001", "TECH002"}
        ),
        (
            {"category": "technology"},
            {"TECH001", "TECH002"}
        ),
        (
            {"min_price": "400", "max_price": "1000"},
            {"TECH001", "MUSIC001"}
        ),
        (
            {"category": "Technology", "max_price": "300"},
            {"TECH002"}
        ),
        (
            {"name": "Nonexistent Event"},
            set()
        ),
        (
            {},
            {"TECH001", "TECH002", "MUSIC001"}
        )
    ]
)
def test_search_events(
    client, user_headers, search_events,
    params, expected_codes
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=user_headers
    )

    assert response.status_code == 200

    actual_codes = {
        event["event_code"]
        for event in response.json()
    }

    assert actual_codes == expected_codes


def test_search_events_by_date_range(
    client, user_headers, search_events
):
    now = datetime.now(timezone.utc)

    response = client.get(
        "/api/events/search",
        params={
            "start_date": (
                now + timedelta(days=4)
            ).isoformat(),
            "end_date": (
                now + timedelta(days=6)
            ).isoformat()
        },
        headers=user_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["event_code"] == "TECH001"


@pytest.mark.parametrize(
    "params",
    [
        {"min_price": "-100"},
        {"max_price": "-100"},
        {"min_price": "1000", "max_price": "100"},
        {"start_date": "invalid-date"},
        {
            "start_date": "2027-02-01T00:00:00Z",
            "end_date": "2027-01-01T00:00:00Z"
        }
    ]
)
def test_invalid_search_filters(
    client, user_headers, params
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=user_headers
    )

    assert response.status_code == 422


def test_unauthenticated_user_cannot_search_events(client):
    response = client.get("/api/events/search")

    assert response.status_code == 401

@pytest.fixture
def existing_event(db_session, event_payload):
    event = Event(
        **{
            **event_payload,
            "event_datetime": datetime.now(timezone.utc)
            + timedelta(days=7)
        }
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    return event


def test_admin_can_update_event(
    client, admin_headers, existing_event,
    event_payload, db_session
):
    event_id = existing_event.id

    event_payload["name"] = "Updated Conference"
    event_payload["venue"] = "Bangalore"
    event_payload["ticket_price"] = "799.99"

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == event_id
    assert data["name"] == "Updated Conference"
    assert data["venue"] == "Bangalore"
    assert Decimal(str(data["ticket_price"])) == Decimal("799.99")

    db_session.expunge_all()

    saved_event = db_session.get(Event, event_id)

    assert saved_event.name == "Updated Conference"
    assert saved_event.venue == "Bangalore"
    assert saved_event.ticket_price == Decimal("799.99")


def test_regular_user_cannot_update_event(
    client, user_headers, existing_event, event_payload
):
    response = client.put(
        f"/api/events/{existing_event.id}",
        json=event_payload,
        headers=user_headers
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_update_event(
    client, existing_event, event_payload
):
    response = client.put(
        f"/api/events/{existing_event.id}",
        json=event_payload
    )

    assert response.status_code == 401


def test_update_nonexistent_event(
    client, admin_headers, event_payload
):
    response = client.put(
        "/api/events/2147483647",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_update_duplicate_event_code_rejected(
    client, admin_headers, existing_event,
    event_payload, db_session
):
    second_event = Event(
        **{
            **event_payload,
            "event_code": "EVT002",
            "event_datetime": datetime.now(timezone.utc)
            + timedelta(days=10)
        }
    )

    db_session.add(second_event)
    db_session.commit()

    event_id = existing_event.id

    event_payload["event_code"] = "EVT002"

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 409

    db_session.expunge_all()

    saved_event = db_session.get(Event, event_id)

    assert saved_event.event_code == "EVT001"


def test_invalid_event_update_rejected(
    client, admin_headers, existing_event,
    event_payload, db_session
):
    event_id = existing_event.id

    event_payload["ticket_price"] = "-500"

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 422

    db_session.expunge_all()

    saved_event = db_session.get(Event, event_id)

    assert saved_event.ticket_price == Decimal("499.99")


def test_admin_can_update_event_code(
    client, admin_headers, existing_event, event_payload
):
    event_payload["event_code"] = "UPDATED001"

    response = client.put(
        f"/api/events/{existing_event.id}",
        json=event_payload,
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["event_code"] == "UPDATED001"
