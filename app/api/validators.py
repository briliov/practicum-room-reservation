"""API validation functions for meeting rooms and reservations."""

from http import HTTPStatus
from typing import TypeVar

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.crud.meeting_room import meeting_room_crud
from app.crud.reservation import reservation_crud
from app.models import MeetingRoom, Reservation
from app.models.meeting_room import CommonMixin
from app.models.user import User

ModelType = TypeVar('ModelType')


async def _get_object_or_404[ModelType: CommonMixin](
    crud: CRUDBase[ModelType],
    obj_id: int,
    session: AsyncSession,
    detail: str,
) -> ModelType:
    """Вернуть объект из БД по ID или выбросить ошибку 404."""
    db_obj = await crud.get(obj_id, session)
    if db_obj is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=detail,
        )
    return db_obj


async def check_reservation_before_edit(
    reservation_id: int, session: AsyncSession, user: User,
) -> Reservation:
    """Return a reservation by ID or raise a 404 error if not found."""
    reservation = await reservation_crud.get(
        obj_id=reservation_id, session=session,
    )
    if not reservation:
        raise HTTPException(status_code=404, detail='Reservation not found!')
    if reservation.user_id != user.id and not user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail=(
                "It is impossible to edit or delete someone else's "
                'reservation!'
            ),
        )
    return reservation


async def check_meeting_room_exists(
    meeting_room_id: int,
    session: AsyncSession,
) -> MeetingRoom:
    """Return a meeting room by ID or raise a 404 error if not found."""
    return await _get_object_or_404(
        crud=meeting_room_crud,
        obj_id=meeting_room_id,
        session=session,
        detail='Переговорка не найдена!',
    )


async def check_name_duplicate(
    room_name: str,
    session: AsyncSession,
) -> None:
    """Check if a meeting room with the given name already exists."""
    room_id = await meeting_room_crud.get_room_id_by_name(room_name, session)
    if room_id is not None:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            detail='Переговорка c таким именем уже существует!',
        )


async def check_reservation_intersections(**kwargs) -> None:
    """Check if the requested time slot overlaps with existing reservations."""
    reservations: list[
        Reservation
    ] = await reservation_crud.get_reservations_at_the_same_time(**kwargs)
    if reservations:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            detail=str(reservations),
        )
