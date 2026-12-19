"""Database connection, declarative base, and async engine setup."""

from collections.abc import AsyncGenerator

from sqlalchemy import Integer
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    declared_attr,
    mapped_column,
)

from app.core.config import settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy declarative models."""


class CommonMixin:
    """Mixin providing automatic lowercase table names and a primary key ID."""

    @declared_attr
    def __tablename__(cls):
        """Generate table name from the model class name in lowercase."""
        return cls.__name__.lower()  # type: ignore

    # Primary key column added to all inheriting models
    id: Mapped[int] = mapped_column(Integer, primary_key=True)


# Create an asynchronous SQLAlchemy engine using the database URL from settings
engine = create_async_engine(settings.database_url)

# Factory for creating asynchronous database sessions
AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine,
    expire_on_commit=False,
)


async def get_async_session() -> AsyncGenerator[AsyncSession]:
    """Yield an asynchronous database session for a request."""
    async with AsyncSessionLocal() as async_session:
        yield async_session
