
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.auth import router as auth_router
from app.api.events import router as events_router
from app.api.bookings import router as bookings_router

from app.core.exception_handlers import (
    validation_exception_handler
)


app = FastAPI()

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)


@app.get("/")
def root():
    return {
        "message": "Event Ticket Booking API is running"
    }
