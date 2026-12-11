
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    AwareDatetime
)


class EventCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_code: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=50
        )
    ]

    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=150
        )
    ]

    venue: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=255
        )
    ]

    category: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=100
        )
    ]

    event_datetime: AwareDatetime

    ticket_price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2
    )

    seats_available: int = Field(
        ge=0,
        le=2147483647,
        strict=True
    )


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    seats_available: int
    created_at: datetime
    updated_at: datetime
