"""Service layer for generating and uploading Excel reports to Yandex Disk."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MeetingRoomBase(BaseModel):
    """Base schema for a meeting room with common optional fields."""

    name: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = None


class MeetingRoomCreate(MeetingRoomBase):
    """Schema for validating incoming data when creating a meeting room."""

    name: str = Field(..., min_length=1, max_length=100)  # type: ignore

    @field_validator('name')
    @classmethod
    def name_cant_be_blank(cls, value: str) -> str:
        """Prohibit a room name consisting only of whitespace characters."""
        if not value.strip():
            raise ValueError(
                'The name of the meeting room cannot be empty or'
                'contain spaces!',
            )
        return value.strip()


class MeetingRoomUpdate(MeetingRoomBase):
    """Schema for validating incoming data when updating a meeting room."""

    @field_validator('name')
    @classmethod
    def name_cant_be_blank(cls, value: str) -> str:
        """Prohibit setting an empty or null name during update."""
        if value is None:
            raise ValueError('Имя переговорки не может быть пустым!')
        return value


class MeetingRoomDB(MeetingRoomCreate):
    """Schema for serializing meeting room data returned from the database."""

    id: int

    model_config = ConfigDict(from_attributes=True)
