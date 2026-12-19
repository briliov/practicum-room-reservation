"""CRUD operations for the MeetingRoom model."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.meeting_room import MeetingRoom


class CRUDMeetingRoom(CRUDBase[MeetingRoom]):
    """CRUD operations for the MeetingRoom model."""

    model: type[MeetingRoom]

    async def get_room_id_by_name(
        self,
        room_name: str,
        session: AsyncSession,
    ) -> int | None:
        """Return a meeting room ID by its name if it exists."""
        db_room_id = await session.execute(
            select(self.model.id).where(self.model.name == room_name),
        )
        return db_room_id.scalars().first()


meeting_room_crud: CRUDMeetingRoom = CRUDMeetingRoom(MeetingRoom)
