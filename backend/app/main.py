from fastapi import FastAPI

app = FastAPI(
    title="Event Ticket Booking System",
    description="REST API for managing events and ticket bookings",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Event Ticket Booking API is running"
    }