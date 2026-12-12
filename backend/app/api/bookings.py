
from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.booking import (
    BookingResponse,
    BookingHistoryResponse
)
from app.services.booking_service import (
    get_my_bookings,
    cancel_booking
)


router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"]
)


@router.get(
    "/me",
    response_model=list[BookingHistoryResponse]
)
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_my_bookings(
        db,
        current_user.id
    )


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel(
    booking_id: Annotated[
        int, Path(gt=0, le=2147483647)
    ],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return cancel_booking(
        db,
        booking_id,
        current_user.id
    )
