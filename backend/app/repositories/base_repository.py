"""Generic async repository providing common CRUD operations."""

from typing import Any, Dict, Generic, List, Optional, Tuple, Type, TypeVar
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic async repository for SQLAlchemy ORM models with soft-delete support."""

    def __init__(self, model: Type[ModelType], db: AsyncSession) -> None:
        self.model = model
        self.db = db

    async def get(self, id: UUID) -> Optional[ModelType]:
        """Fetch a single record by primary key, excluding soft-deleted records."""
        result = await self.db.execute(
            select(self.model).where(
                self.model.id == id,
                self.model.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_or_404(self, id: UUID) -> ModelType:
        """Fetch a record or raise HTTP 404 if not found."""
        obj = await self.get(id)
        if obj is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} with id '{id}' not found.",
            )
        return obj

    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 20,
        filters: Dict[str, Any] = {},
    ) -> Tuple[List[ModelType], int]:
        """Fetch multiple records with optional equality filters and pagination."""
        query = select(self.model).where(self.model.deleted_at.is_(None))
        for field, value in filters.items():
            if hasattr(self.model, field) and value is not None:
                query = query.where(getattr(self.model, field) == value)

        # Count
        count_query = select(func.count()).select_from(
            query.order_by(None).subquery()
        )
        count_result = await self.db.execute(count_query)
        total = count_result.scalar_one()

        # Fetch
        result = await self.db.execute(
            query.offset(skip).limit(limit)
        )
        items = list(result.scalars().all())
        return items, total

    async def create(self, obj_in: Dict[str, Any]) -> ModelType:
        """Create a new record from the provided dict."""
        obj = self.model(**obj_in)
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def update(self, id: UUID, obj_in: Dict[str, Any]) -> ModelType:
        """Update an existing record by id. Raises 404 if not found."""
        obj = await self.get_or_404(id)
        for field, value in obj_in.items():
            if hasattr(obj, field):
                setattr(obj, field, value)
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def soft_delete(self, id: UUID) -> bool:
        """Soft-delete a record by setting deleted_at. Returns True on success."""
        obj = await self.get_or_404(id)
        obj.soft_delete()
        self.db.add(obj)
        await self.db.flush()
        return True

    async def hard_delete(self, id: UUID) -> bool:
        """Permanently delete a record from the database."""
        obj = await self.get_or_404(id)
        await self.db.delete(obj)
        await self.db.flush()
        return True

    async def exists(self, **kwargs: Any) -> bool:
        """Return True if any non-deleted record matches the given kwargs."""
        query = select(func.count()).select_from(self.model).where(
            self.model.deleted_at.is_(None)
        )
        for field, value in kwargs.items():
            if hasattr(self.model, field):
                query = query.where(getattr(self.model, field) == value)
        result = await self.db.execute(query)
        return result.scalar_one() > 0
