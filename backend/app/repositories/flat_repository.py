"""Repository for Flat model operations."""

from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.flat import Flat
from app.constants.enums import FlatStatus
from app.repositories.base_repository import BaseRepository


class FlatRepository(BaseRepository[Flat]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Flat, db)

    async def get_by_number(
        self, building_id: UUID, flat_number: str
    ) -> Optional[Flat]:
        """Find a flat by building + flat number."""
        result = await self.db.execute(
            select(Flat).where(
                Flat.building_id == building_id,
                Flat.flat_number == flat_number,
                Flat.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_by_building(
        self,
        building_id: UUID,
        status: Optional[str] = None,
        flat_type: Optional[str] = None,
    ) -> List[Flat]:
        """List all flats for a building with optional status/type filters."""
        query = select(Flat).where(
            Flat.building_id == building_id,
            Flat.deleted_at.is_(None),
        )
        if status:
            query = query.where(Flat.status == status)
        if flat_type:
            query = query.where(Flat.flat_type == flat_type)
        query = query.order_by(Flat.flat_number)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_summary(self, building_id: UUID) -> Dict:
        """Return counts by status and flat type for a building."""
        # By status
        status_result = await self.db.execute(
            select(Flat.status, func.count(Flat.id)).where(
                Flat.building_id == building_id,
                Flat.deleted_at.is_(None),
            ).group_by(Flat.status)
        )
        by_status = {row[0]: row[1] for row in status_result.all()}

        # By type
        type_result = await self.db.execute(
            select(Flat.flat_type, func.count(Flat.id)).where(
                Flat.building_id == building_id,
                Flat.deleted_at.is_(None),
                Flat.flat_type.isnot(None),
            ).group_by(Flat.flat_type)
        )
        by_type = {row[0]: row[1] for row in type_result.all()}

        total_result = await self.db.execute(
            select(func.count(Flat.id)).where(
                Flat.building_id == building_id,
                Flat.deleted_at.is_(None),
            )
        )
        total = total_result.scalar_one()

        return {
            "total": total,
            "by_status": by_status,
            "by_type": by_type,
        }

    async def get_vacant_flats(self, building_id: UUID) -> List[Flat]:
        """Return all vacant flats for a building."""
        result = await self.db.execute(
            select(Flat).where(
                Flat.building_id == building_id,
                Flat.status == FlatStatus.VACANT,
                Flat.deleted_at.is_(None),
            ).order_by(Flat.flat_number)
        )
        return list(result.scalars().all())
