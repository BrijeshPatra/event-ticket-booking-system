
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import require_admin
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse
from app.services.event_service import create_event
from app.core.dependencies import get_current_user
from app.services.event_service import list_upcoming_events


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
