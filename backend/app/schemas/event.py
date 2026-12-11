
from datetime import datetime
from decimal import Decimal
from typing import Annotated
from pydantic import model_validator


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


class EventSearchFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, max_length=150)
    venue: str | None = Field(default=None, max_length=255)
    category: str | None = Field(default=None, max_length=100)

    start_date: AwareDatetime | None = None
    end_date: AwareDatetime | None = None

    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_ranges(self):
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError(
                "min_price cannot exceed max_price"
            )

        if (
            self.start_date is not None
            and self.end_date is not None
            and self.start_date > self.end_date
        ):
            raise ValueError(
                "start_date cannot exceed end_date"
            )

        return self

class AddSeatsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seats: int = Field(
        gt=0,
        le=2147483647,
        strict=True
    )