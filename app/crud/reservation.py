"""CRUD operations for meeting room reservations."""

from datetime import datetime

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models import Reservation, User


class CRUDReservation(CRUDBase[Reservation]):
    """CRUD operations for the Reservation model."""

    model: type[Reservation]

    async def get_reservations_at_the_same_time(
        *,
        self,
        from_reserve: datetime,
        to_reserve: datetime,
        meetingroom_id: int,
        reservation_id: int | None = None,
        session: AsyncSession,
    ) -> list[Reservation]:
        """Return reservations overlapping with the given time range and room."""
        statement = select(self.model).where(
            self.model.meetingroom_id == meetingroom_id,
            and_(
                from_reserve <= self.model.to_reserve,
                to_reserve >= self.model.from_reserve,
            ),
        )
        if reservation_id is not None:
            statement = statement.where(self.model.id != reservation_id)
        reservations = await session.execute(statement)
        return list(reservations.scalars().all())

    async def get_future_reservations_for_room(
        self,
        room_id: int,
        session: AsyncSession,
    ) -> list[Reservation]:
        """Return future reservations for the given meeting room."""
        reservations = await session.execute(
            select(self.model).where(
                self.model.meetingroom_id == room_id,
                self.model.to_reserve > datetime.now(),
            )
        )
        return list(reservations.scalars().all())

    async def get_by_user(self, session: AsyncSession, user: User):
        """Return all reservations made by the specified user."""
        reservations = await session.execute(
            select(Reservation).where(Reservation.user_id == user.id)
        )
        return reservations.scalars().all()

    async def get_count_res_at_the_same_time(
        self,
        from_reserve: datetime,
        to_reserve: datetime,
        session: AsyncSession,
    ) -> list[dict[str, int]]:
        """Return reservation counts grouped by meeting room within time range."""
        statement = (
            select(
                self.model.meetingroom_id,
                func.count(self.model.id).label('count'),
            )
            .where(
                self.model.from_reserve >= from_reserve,
                self.model.to_reserve <= to_reserve,
            )
            .group_by(self.model.meetingroom_id)
        )
        result = await session.execute(statement)
        return [
            {
                'meetingroom_id': meetingroom_id,
                'count': count,
            }
            for meetingroom_id, count in result.all()
        ]


reservation_crud: CRUDReservation = CRUDReservation(Reservation)
