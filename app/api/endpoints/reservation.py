"""API endpoints for managing room reservations."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import SessionDep
from app.api.validators import (
    check_meeting_room_exists,
    check_reservation_before_edit,
    check_reservation_intersections,
)
from app.core.user import current_user
from app.crud import reservation_crud
from app.models import Reservation, User
from app.schemas.reservation import (
    ReservationCreate,
    ReservationDB,
    ReservationUpdate,
)

router = APIRouter()


@router.post('/', response_model=ReservationDB)
async def create_reservation(
    reservation: ReservationCreate,
    session: SessionDep,
    user: Annotated[User, Depends(current_user)],
) -> Reservation:
    """Create a new meeting room reservation after validating room and time."""
    await check_meeting_room_exists(
        meeting_room_id=reservation.meetingroom_id,
        session=session,
    )
    await check_reservation_intersections(
        **reservation.model_dump(), session=session,
    )
    new_reservation = await reservation_crud.create(
        obj_in=reservation, session=session, user=user,
    )
    return new_reservation


@router.get(
    '/',
    response_model=list[ReservationDB],
    response_model_exclude_none=True,
)
async def get_all_reservations(
    session: SessionDep,
):
    """Return a list of all existing reservations."""
    return await reservation_crud.get_multi(session=session)


@router.delete(
    '/{reservation_id}',
    response_model=ReservationDB,
    response_model_exclude_none=True,
)
async def delete_reservation(
    reservation_id: int,
    session: SessionDep,
    user: Annotated[User, Depends(current_user)],
):
    """Delete an existing reservation by ID."""
    reservation = await check_reservation_before_edit(
        reservation_id, session, user,
    )
    reservation = await reservation_crud.remove(reservation, session)
    return reservation


@router.patch('/{reservation_id}', response_model=ReservationDB)
async def update_reservation(
    reservation_id: int,
    obj_in: ReservationUpdate,
    session: SessionDep,
    user: Annotated[User, Depends(current_user)],
):
    """Update an existing reservation by ID."""
    reservation = await check_reservation_before_edit(
        reservation_id, session, user,
    )
    await check_reservation_intersections(
        **obj_in.model_dump(),
        reservation_id=reservation_id,
        meetingroom_id=reservation.meetingroom_id,
        session=session,
    )
    reservation = await reservation_crud.update(
        db_obj=reservation,
        obj_in=obj_in,
        session=session,
    )
    return reservation


@router.get(
    '/my_reservations',
    response_model=list[ReservationDB],
    response_model_exclude={'user_id'},
)
async def get_my_reservations(
    session: SessionDep,
    user: Annotated[User, Depends(current_user)],
):
    """Return all reservations for the current user."""
    reservations = await reservation_crud.get_by_user(
        session=session, user=user,
    )
    return reservations
