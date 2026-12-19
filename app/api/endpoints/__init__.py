"""API endpoint routers package."""

from app.api.endpoints.meeting_room import router as meeting_room_router
from app.api.endpoints.reservation import router as reservation_router
from app.api.endpoints.user import router as user_router
from app.api.endpoints.yandex import router as yandex_router

__all__ = (
    'meeting_room_router',
    'reservation_router',
    'user_router',
    'yandex_router',
)
