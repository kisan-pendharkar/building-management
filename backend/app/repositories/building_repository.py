"""Repository for Building model operations."""

from typing import Optional, Tuple, List
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.building import Building
from app.models.flat import Flat
from app.models.member import Member
from app.constants.enums import FlatStatus
from app.repositories.base_repository import BaseRepository


class BuildingRepository(BaseRepository[Building]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Building, db)

    async def get_by_name(self, name: str) -> Optional[Building]:
        """Find a building by exact name (case-insensitive)."""
        result = await self.db.execute(
            select(Building).where(
                func.lower(Building.name) == name.lower(),
                Building.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_with_stats(self, building_id: UUID) -> dict:
        """Return building dict enriched with flat and member counts."""
        building = await self.get_or_404(building_id)

        total_flats_result = await self.db.execute(
            select(func.count(Flat.id)).where(
                Flat.building_id == building_id,
                Flat.deleted_at.is_(None),
            )
        )
        total_flats = total_flats_result.scalar_one()

        occupied_result = await self.db.execute(
            select(func.count(Flat.id)).where(
                Flat.building_id == building_id,
                Flat.status == FlatStatus.OCCUPIED,
                Flat.deleted_at.is_(None),
            )
        )
        occupied_flats = occupied_result.scalar_one()

        total_members_result = await self.db.execute(
            select(func.count(Member.id)).where(
                Member.building_id == building_id,
                Member.is_active == True,
                Member.deleted_at.is_(None),
            )
        )
        total_members = total_members_result.scalar_one()

        return {
            "building": building,
            "total_flats": total_flats,
            "occupied_flats": occupied_flats,
            "vacant_flats": total_flats - occupied_flats,
            "total_members": total_members,
        }

    async def search(
        self, query: str, skip: int = 0, limit: int = 20
    ) -> Tuple[List[Building], int]:
        """Search buildings by name, city, or state."""
        like = f"%{query}%"
        base_query = select(Building).where(
            Building.deleted_at.is_(None),
            or_(
                Building.name.ilike(like),
                Building.city.ilike(like),
                Building.state.ilike(like),
            ),
        )
        count_result = await self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        )
        total = count_result.scalar_one()

        result = await self.db.execute(base_query.offset(skip).limit(limit))
        return list(result.scalars().all()), total
