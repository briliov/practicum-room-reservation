"""Base CRUD class for asynchronous SQLAlchemy database operations."""

from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import CommonMixin
from app.models.user import User


class CRUDBase[ModelType: CommonMixin]:
    """Base class with default async CRUD methods for a database model."""

    def __init__(self, model: type[ModelType]) -> None:
        """Initialize the CRUD instance with a specific SQLAlchemy model."""
        self.model = model

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ) -> ModelType | None:
        """Retrieve a single record from the database by its ID."""
        db_obj = await session.execute(
            select(self.model).where(self.model.id == obj_id),
        )
        return db_obj.scalars().first()

    async def get_multi(
        self,
        session: AsyncSession,
    ) -> list[ModelType]:
        """Retrieve all records of the model from the database."""
        db_objs = await session.execute(select(self.model))
        return list(db_objs.scalars().all())

    async def create(
        self,
        obj_in,
        session: AsyncSession,
        user: User | None = None,
    ) -> ModelType:
        """Create a new database record from a Pydantic schema."""
        obj_in_data = obj_in.model_dump()
        if user is not None:
            obj_in_data['user_id'] = user.id
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db_obj: ModelType,
        obj_in: BaseModel,
        session: AsyncSession,
    ) -> ModelType:
        """Update a database record with fields from the input schema."""
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.model_dump(exclude_unset=True)

        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(
        self,
        db_obj: ModelType,
        session: AsyncSession,
    ) -> ModelType:
        """Delete a record from the database and return the removed object."""
        await session.delete(db_obj)
        await session.commit()
        return db_obj
