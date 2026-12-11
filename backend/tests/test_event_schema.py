
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.event import EventCreate


def valid_event_data():
    return {
        "event_code": "EVT001",
        "name": "Tech Conference",
        "venue": "Bhubaneswar",
        "category": "Technology",
        "event_datetime": datetime.now(timezone.utc)
        + timedelta(days=7),
        "ticket_price": "499.99",
        "seats_available": 100
    }


def test_valid_event_schema():
    event = EventCreate(**valid_event_data())

    assert event.event_code == "EVT001"
    assert event.name == "Tech Conference"
    assert event.ticket_price == Decimal("499.99")
    assert event.seats_available == 100


@pytest.mark.parametrize(
    "field, value",
    [
        ("event_code", ""),
        ("name", ""),
        ("venue", "   "),
        ("category", ""),
        ("ticket_price", "-100.00"),
        ("ticket_price", "499.999"),
        ("seats_available", -10),
        ("seats_available", 2.5),
        ("seats_available", True),
    ]
)
def test_invalid_event_fields(field, value):
    data = valid_event_data()
    data[field] = value

    with pytest.raises(ValidationError):
        EventCreate(**data)


def test_event_datetime_requires_timezone():
    data = valid_event_data()
    data["event_datetime"] = datetime.now() + timedelta(days=7)

    with pytest.raises(ValidationError):
        EventCreate(**data)


def test_event_rejects_unknown_fields():
    data = valid_event_data()
    data["id"] = 100

    with pytest.raises(ValidationError):
        EventCreate(**data)
