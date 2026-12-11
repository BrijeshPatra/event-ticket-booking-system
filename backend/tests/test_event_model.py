
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.models.event import Event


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
