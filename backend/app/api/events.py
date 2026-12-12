
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import require_admin
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse
from app.services.event_service import create_event
from app.core.dependencies import get_current_user
from app.services.event_service import list_upcoming_events
from typing import Annotated
from fastapi import Query
from app.schemas.event import EventSearchFilters
from app.services.event_service import search_events
from fastapi import Path
from app.services.event_service import update_event
from fastapi import Response
from app.schemas.event import AddSeatsRequest
from app.services.event_service import delete_event, add_seats
from app.schemas.booking import BookingRequest, BookingResponse
from app.services.booking_service import book_event
router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create(
    request: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    return create_event(db, request)


@router.get(
    "",
    response_model=list[EventResponse]
)
def list_events(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return list_upcoming_events(db)


@router.get(
    "/search",
    response_model=list[EventResponse]
)
def search(
    filters: Annotated[EventSearchFilters, Query()],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return search_events(db, filters)


@router.put(
    "/{event_id}",
    response_model=EventResponse
)
def update(
    event_id: Annotated[int, Path(gt=0, le=2147483647)],
    request: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    return update_event(db, event_id, request)


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(
    event_id: Annotated[int, Path(gt=0, le=2147483647)],
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    delete_event(db, event_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse
)
def increase_seats(
    event_id: Annotated[int, Path(gt=0, le=2147483647)],
    request: AddSeatsRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    return add_seats(db, event_id, request)

@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book(
    event_id: Annotated[int, Path(gt=0, le=2147483647)],
    request: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return book_event(
        db,
        event_id,
        current_user.id,
        request
    )