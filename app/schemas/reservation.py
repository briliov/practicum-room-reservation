"""Schemas for reservatioon."""

from datetime import datetime, timedelta
from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

FROM_TIME = (datetime.now() + timedelta(minutes=10)).isoformat(
    timespec='minutes',
)
TO_TIME = (datetime.now() + timedelta(hours=1)).isoformat(timespec='minutes')


class ReservationBase(BaseModel):
    """Base schema for reservation with common required fields."""

    from_reserve: datetime = Field(..., examples=[FROM_TIME])
    to_reserve: datetime = Field(..., examples=[TO_TIME])

    model_config = ConfigDict(extra='forbid')


class ReservationUpdate(ReservationBase):
    """Schema for validating data when updating a reservation."""

    @model_validator(mode='after')
    def check_from_reserve_before_to_reserve(self) -> Self:
        """Ensure the reservation start time is earlier than the end time."""
        if self.to_reserve <= self.from_reserve:
            raise ValueError(
                'The start time of the booking cannot be '
                'greater than the end time',
            )
        return self

    @field_validator('from_reserve')
    @classmethod
    def check_from_reserve_later_than_now(cls, value: datetime) -> datetime:
        """Ensure the reservation start time is not in the past."""
        if value <= datetime.now():
            raise ValueError(
                'Время начала бронирования не может быть '
                'меньше текущего времени',
            )
        return value


class ReservationCreate(ReservationUpdate):
    """Schema for validating data when creating a reservation."""

    meetingroom_id: int


class ReservationDB(ReservationBase):
    """Schema for serializing reservation data from the database."""

    id: int
    meetingroom_id: int
    user_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
