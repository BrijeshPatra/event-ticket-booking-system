
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking
from app.schemas.booking import BookingRequest
from app.services.booking_service import (
    book_event,
    cancel_booking
)


@pytest.fixture
def concurrent_data(test_engine):

    unique_id = uuid4().hex

    with Session(test_engine) as db:

        user = User(
            name="Concurrency User",
            email=f"{unique_id}@example.com",
            hashed_password="test_hash",
            role="user"
        )

        event = Event(
            event_code=unique_id,
            name="Concurrency Event",
            venue="Bhubaneswar",
            category="Technology",
            event_datetime=datetime.now(timezone.utc)
            + timedelta(days=7),
            ticket_price=Decimal("500.00"),
            seats_available=5
        )

        db.add_all([user, event])
        db.flush()

        user_id = user.id
        event_id = event.id

        db.commit()

    try:
        yield user_id, event_id

    finally:
        with Session(test_engine) as db:

            db.execute(
                delete(Booking).where(
                    Booking.event_id == event_id
                )
            )

            db.execute(
                delete(Event).where(Event.id == event_id)
            )

            db.execute(
                delete(User).where(User.id == user_id)
            )

            db.commit()


def test_concurrent_booking_prevents_overselling(
    test_engine, concurrent_data
):

    user_id, event_id = concurrent_data

    barrier = Barrier(2, timeout=10)

    def attempt_booking():

        with Session(test_engine) as db:

            barrier.wait()

            try:
                book_event(
                    db,
                    event_id,
                    user_id,
                    BookingRequest(tickets=4)
                )

                return 201

            except HTTPException as exc:
                return exc.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:

        first = executor.submit(attempt_booking)
        second = executor.submit(attempt_booking)

        results = [
            first.result(timeout=20),
            second.result(timeout=20)
        ]

    assert sorted(results) == [201, 409]

    with Session(test_engine) as db:

        event = db.get(Event, event_id)

        bookings = db.scalars(
            select(Booking).where(
                Booking.event_id == event_id
            )
        ).all()

        assert event.seats_available == 1
        assert len(bookings) == 1
        assert bookings[0].tickets == 4


def test_concurrent_cancellation_restores_seats_once(
    test_engine, concurrent_data
):

    user_id, event_id = concurrent_data

    with Session(test_engine) as db:

        booking = book_event(
            db,
            event_id,
            user_id,
            BookingRequest(tickets=2)
        )

        booking_id = booking.id

    barrier = Barrier(2, timeout=10)

    def attempt_cancellation():

        with Session(test_engine) as db:

            barrier.wait()

            try:
                cancel_booking(
                    db,
                    booking_id,
                    user_id
                )

                return 200

            except HTTPException as exc:
                return exc.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:

        first = executor.submit(attempt_cancellation)
        second = executor.submit(attempt_cancellation)

        results = [
            first.result(timeout=20),
            second.result(timeout=20)
        ]

    assert sorted(results) == [200, 409]

    with Session(test_engine) as db:

        event = db.get(Event, event_id)
        booking = db.get(Booking, booking_id)

        assert event.seats_available == 5
        assert booking.status == "cancelled"
