"""Repository for Visitor model operations."""

from datetime import date, datetime, timezone
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.visitor import Visitor
from app.repositories.base_repository import BaseRepository


class VisitorRepository(BaseRepository[Visitor]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Visitor, db)

    async def get_active_visitors(self, building_id: UUID) -> List[Visitor]:
        """Return visitors currently checked in (no check_out_time)."""
        result = await self.db.execute(
            select(Visitor).where(
                Visitor.building_id == building_id,
                Visitor.check_out_time.is_(None),
                Visitor.deleted_at.is_(None),
            ).order_by(Visitor.check_in_time.desc())
        )
        return list(result.scalars().all())

    async def get_by_flat(
        self,
        flat_id: UUID,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> List[Visitor]:
        """Get visitor log for a flat with optional date range."""
        query = select(Visitor).where(
            Visitor.flat_id == flat_id,
            Visitor.deleted_at.is_(None),
        )
        if date_from:
            query = query.where(Visitor.check_in_time >= datetime.combine(date_from, datetime.min.time()))
        if date_to:
            query = query.where(Visitor.check_in_time <= datetime.combine(date_to, datetime.max.time()))
        result = await self.db.execute(
            query.order_by(Visitor.check_in_time.desc())
        )
        return list(result.scalars().all())

    async def checkout(self, visitor_id: UUID) -> Visitor:
        """Record the check-out time for a visitor."""
        visitor = await self.get_or_404(visitor_id)
        visitor.check_out_time = datetime.now(timezone.utc)
        self.db.add(visitor)
        await self.db.flush()
        await self.db.refresh(visitor)
        return visitor
