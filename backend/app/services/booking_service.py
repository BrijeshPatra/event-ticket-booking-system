from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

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