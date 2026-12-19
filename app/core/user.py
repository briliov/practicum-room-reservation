"""Core user authentication and management configuration."""

from collections.abc import AsyncGenerator
import logging
from typing import Annotated

from fastapi import Depends, Request
from fastapi_users import (
    BaseUserManager,
    FastAPIUsers,
    IntegerIDMixin,
    InvalidPasswordException,
    schemas,
)
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_async_session
from app.models.user import User

logger = logging.getLogger(__name__)


#  Transfer and strategy
bearer_transport = BearerTransport(tokenUrl='auth/jwt/login')


def get_jwt_strategy() -> JWTStrategy:
    """Return a JWT strategy instance configured with secret and lifetime."""
    return JWTStrategy(secret=settings.secret, lifetime_seconds=3600)


auth_backend = AuthenticationBackend(
    name='jwt',
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)


# User Managing and getting manager
class UserManager(IntegerIDMixin, BaseUserManager[User, int]):
    """Manage user business logic, validation, and lifecycle hooks."""

    async def validate_password(
        self,
        password: str,
        user: schemas.BaseUserCreate | User,
    ) -> None:
        """Validate user password length and ensure it excludes email."""
        if len(password) < 3:
            raise InvalidPasswordException(
                reason='Password must be at least 3 characters long',
            )
        if user.email in password:
            raise InvalidPasswordException(
                reason='Password must not contain your email',
            )

    async def on_after_register(
        self,
        user: User,
        request: Request | None = None,
    ) -> None:
        """Perform post-registration actions for a newly created user."""
        logger.info('User %s has been registered.', user.email)


async def get_user_db(
    session: Annotated[AsyncSession, Depends(get_async_session)],
) -> AsyncGenerator[SQLAlchemyUserDatabase]:
    """Yield an asynchronous SQLAlchemy user database adapter."""
    yield SQLAlchemyUserDatabase(session, User)


async def get_user_manager(
    user_db: Annotated[SQLAlchemyUserDatabase, Depends(get_user_db)],
) -> AsyncGenerator[UserManager]:
    """Yield a UserManager instance configured with the user database."""
    yield UserManager(user_db)


# Worker

fastapi_users = FastAPIUsers[User, int](
    get_user_manager,
    [auth_backend],
)

current_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)
