
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.booking import Booking
from app.schemas.booking import BookingRequest
from app.services.event_service import get_event_for_update


def book_event(
    db: Session,
    event_id: int,
    user_id: int,
    request: BookingRequest
) -> Booking:

    try:
        event = get_event_for_update(db, event_id)

        if event.event_datetime <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Event has already started"
            )

        if request.tickets > event.seats_available:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Insufficient available seats"
            )

        total_price = event.ticket_price * request.tickets

        event.seats_available -= request.tickets

        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=request.tickets,
            total_price=total_price,
            status="confirmed"
        )

        db.add(booking)
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(booking)

    return booking



def get_my_bookings(
    db: Session,
    user_id: int
) -> list[Booking]:

    statement = (
        select(Booking)
        .options(selectinload(Booking.event))
        .where(Booking.user_id == user_id)
        .order_by(
            Booking.booked_at.desc(),
            Booking.id.desc()
        )
    )

    return list(db.scalars(statement).all())


def cancel_booking(
    db: Session,
    booking_id: int,
    user_id: int
) -> Booking:

    try:
        booking = db.get(Booking, booking_id)

        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )

        if booking.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot cancel another user's booking"
            )

        # Acquire event lock first
        event = get_event_for_update(
            db, booking.event_id
        )

        # Acquire booking lock and reload latest state
        statement = (
            select(Booking)
            .where(Booking.id == booking_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        booking = db.scalar(statement)

        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )

        if booking.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot cancel another user's booking"
            )

        if booking.status != "confirmed":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Booking is already cancelled"
            )

        if event.event_datetime <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Event has already started"
            )

        restored_seats = (
            event.seats_available + booking.tickets
        )

        if restored_seats > 2147483647:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Seat capacity exceeds maximum allowed limit"
            )

        event.seats_available = restored_seats

        booking.status = "cancelled"

        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(booking)

    return booking
