from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.events import router as events_router
from app.api.bookings import router as bookings_router


app = FastAPI()

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)


@app.get("/")
def root():
    return {
        "message": "Event Ticket Booking API is running"
    }