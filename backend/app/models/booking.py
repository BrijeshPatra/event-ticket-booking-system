
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base
from app.models.user import User
from app.models.event import Event


class Booking(Base):

    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "tickets > 0",
            name="ck_bookings_tickets"
        ),
        CheckConstraint(
            "total_price >= 0",
            name="ck_bookings_total_price"
        ),
        CheckConstraint(
            "status IN ('confirmed', 'cancelled')",
            name="ck_bookings_status"
        )
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    tickets: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    total_price: Mapped[Decimal] = mapped_column(
        Numeric(22, 2),
        nullable=False
    )

    booked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="confirmed",
        server_default="confirmed"
    )

    user: Mapped[User] = relationship()

    event: Mapped[Event] = relationship()
